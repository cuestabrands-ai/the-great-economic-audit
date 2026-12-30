"""Disjoint, null-aware evidence screening. Run with 4B, 7B and then score."""
from rotating import (sample, cohort, fresh, abstracts, source, files, sha, engines,
                      labels, orders, metrics, merge, choices)
from pathlib import Path
import json,os,re,sys
R=Path('validation/v4')

def retrieve(r,text):
    def terms(x):
        return {w[:6] for w in re.findall('[a-z]{3,}',x.lower())
                if w not in 'and the this that are was with from for their effect effects'.split()}
    a,b=terms(r['treatment']),terms(r['outcome'])
    def rank(s):
        v=terms(s)
        return (len(a&v)/max(1,len(a))+len(b&v)/max(1,len(b))
                +.45*bool(a&v and b&v)
                +.25*bool(re.search(r'find|lower|higher|reduce|increase|declin|decreas|improv',s,re.I))
                +.35*bool(re.search(r'no evidence|significant|little|no effect|unchanged|insensitive',s,re.I)))
    lines=re.split(r'(?<=[.!?]) +',text)
    ids=sorted(range(len(lines)),key=lambda i:rank(lines[i]),reverse=True)[:2]
    return ' '.join(lines[i][:310] for i in sorted(ids))

def cases():
    used={uid for uid,*_ in [*sample(),*cohort(),*fresh()]}
    lines={d:(source/f'tasks/task1_{d}.jsonl').read_bytes().splitlines() for d in files}
    excluded={json.loads(l)['paper_id'] for block in lines.values() for l in block if sha(l)[:20] in used}
    if len(excluded)!=288:raise ValueError('Cohort mismatch')
    data=abstracts()
    for sign,n in [('None',12),('-',48),('+',48)]:
        for domain,block in lines.items():
            count=0
            for line in sorted(block,key=lambda x:sha(b'GEA-v4-009-010'+x)):
                r=json.loads(line)
                pid=r['paper_id']
                if pid in excluded or r['sign']!=sign or len(data.get(pid,''))<100:continue
                excluded.add(pid)
                yield sha(line)[:20],domain,sign,(r['treatment'],r['outcome'],retrieve(r,data[pid]))
                count+=1
                if count==n:break
            if count!=n:raise ValueError('Insufficient data')

def layout(uid,i):
    base=sorted(choices,key=lambda x:sha((uid+x).encode()))
    return base if i==0 else base[1:]+base[:1]

def question(facts,o):
    t,y,s=facts
    opts=' '.join(k+'. '+choices[v] for k,v in zip('ABCD',o))
    return f"""Evidence: {s}
Reported effect of {t} on {y}? Check direction. A null needs explicit evidence. If missing, choose cannot tell.
{opts}
One letter only."""
def run(tag):
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from mlx_lm import load,batch_generate
    from mlx_lm.sample_utils import make_sampler
    name,rev=engines[tag]
    model,tok=load(str(Path('.tools/hf/hub')/('models--mlx-community--'+name)/'snapshots'/rev))
    jobs=[(uid,i,tok.apply_chat_template([dict(role='user',content=question(facts,layout(uid,i)))],tokenize=True,
          add_generation_prompt=True,enable_thinking=False)) for uid,_,_,facts in cases() for i in range(2)]
    jobs.sort(key=lambda j:len(j[2]))
    preds={}
    for start in range(0,len(jobs),8):
        batch=jobs[start:start+8]
        out=batch_generate(model,tok,[j[2] for j in batch],max_tokens=1,sampler=make_sampler(temp=0))
        for (uid,i,_),txt in zip(batch,out.texts,strict=True):
            preds.setdefault(uid,['',''])[i]=txt.strip() if txt.strip() in list('ABCD') else '?'
        print(tag,start+len(batch),flush=True)
    (R/(tag+'.json')).write_text(json.dumps(preds,sort_keys=True,indent=1)+'\n')
def normalize(uid,token,i):
    if token=='?':return '?'
    if token not in list('ABCD'):raise ValueError('Invalid token')
    sign=layout(uid,i)['ABCD'.index(token)]
    return '?' if sign=='unknown' else 'ABC'[orders[i].index(sign)]
def evaluate():
    raw={tag:json.loads((R/(tag+'.json')).read_text()) for tag in engines}
    batch=list(cases())
    if len(batch)!=216 or any(set(x)!={c[0] for c in batch} for x in raw.values()):raise ValueError('Incomplete run')
    rows=[]
    for uid,domain,label,_ in batch:
        pairs={k:[normalize(uid,c,i) for i,c in enumerate(v[uid])] for k,v in raw.items()}
        rows.append((domain,label,pairs,merge(list(pairs.values()))))
    res={'all':metrics(rows)}
    for key in labels+['econ','finance']:res[key]=metrics([r for r in rows if key in r[:2]])
    a=res['all']
    res['macro_correct_share']=sum(res[k]['correct_share'] for k in labels)/3
    res['meets_screen']=a['coverage']>=.7 and (a['accuracy'] or 0)>=.9 and min(res[k]['correct_share'] for k in labels)>=.75
    res['autonomous_publication']=False
    return res
if __name__=='__main__':
    if sys.argv[1]=='score':(R/'results.json').write_text(json.dumps(evaluate(),indent=2)+'\n')
    else:run(sys.argv[1])
