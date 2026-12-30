"""Evidence-conditioned review. Keep the old cohort and predictions unchanged."""
import csv,io,json,re,os,sys
from pathlib import Path
from benchmark import sha,sample,orders,engines,labels,files
from score_external import metrics
R=Path('validation/v2')
source=Path('.tools/v3/econ/data')
def abstracts():
    raw=(source/'metadata/abs.csv').read_bytes()
    if sha(raw)!='c5b5fce5cb57803f244a49d7afb0ea3b8cfe195e273d228301d02f98fb9d7f68':
        raise ValueError('Unexpected abstracts')
    out={}
    for row in csv.reader(io.StringIO(raw.decode())):
        line=','.join(row).rstrip(',')
        m=re.fullmatch(r'w(\d+)\t(.+)',line,re.S)
        if m: out[int(m[1])]=' '.join(m[2].split())
    return out

def evidence(e,text):
    stop=set('the and that this with for are from through into has was have their using'.split())
    def terms(x):
        return {w[:6] for w in re.findall('[a-z]{3,}',x.lower()) if w not in stop}
    t,o=terms(e['treatment']),terms(e['outcome'])
    def relevance(s):
        v=terms(s)
        return (len(v&o)/max(len(o),1)+len(v&t)/max(len(t),1),
                bool(re.search(r'find|result|significant|effect',s,re.I)))
    return max(re.split(r'(?<=[.!?]) +',text),key=relevance)[:520]

def cohort():
    excluded=set()
    for domain in files:
        old={key for key,d,_,_ in sample() if d==domain}
        raw=(source/f'tasks/task1_{domain}.jsonl').read_bytes()
        for line in raw.splitlines():
            if sha(line)[:20] in old: excluded.add(json.loads(line)['paper_id'])
    if len(excluded)!=96:raise ValueError('Old cohort mismatch')
    data=abstracts()
    for domain in files:
        lines=(source/f'tasks/task1_{domain}.jsonl').read_bytes().splitlines()
        lines.sort(key=lambda line:sha(b'GEA-006-008-v2'+line))
        for sign in labels:
            n=0
            for line in lines:
                r=json.loads(line)
                pid=r['paper_id']
                if pid in excluded or len(data.get(pid,''))<100 or r['sign']!=sign:continue
                excluded.add(pid)
                yield sha(line)[:20],domain,sign,(r['treatment'],r['outcome'],evidence(r,data[pid]))
                n+=1
                if n==16:break
            if n!=16:raise ValueError('Not enough papers')

def prompt(facts,order):
    t,y,s=facts
    terms={'+':'increases','-':'decreases','None':'explicitly insignificant or no effect'}
    choices=' '.join(k+' '+terms[l] for k,l in zip('ABC',order))
    return f"""Read the evidence only. What effect of {t} on {y} is reported?
Excerpt: {s}
{choices} D not stated or ambiguous.
Missing evidence is D, not a null effect. Reply with one letter only."""

def run(tag):
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from mlx_lm import load,batch_generate
    from mlx_lm.sample_utils import make_sampler
    name,rev=engines[tag]
    model,tok=load(str(Path('.tools/hf/hub')/('models--mlx-community--'+name)/'snapshots'/rev))
    jobs=[(uid,i,tok.apply_chat_template([dict(role='user',content=prompt(facts,o))],tokenize=True,
          add_generation_prompt=True,enable_thinking=False)) for uid,_,_,facts in cohort() for i,o in enumerate(orders)]
    jobs.sort(key=lambda j:len(j[2]))
    preds={}
    for start in range(0,len(jobs),8):
        batch=jobs[start:start+8]
        out=batch_generate(model,tok,[j[2] for j in batch],max_tokens=1,sampler=make_sampler(temp=0))
        for (uid,i,_),txt in zip(batch,out.texts,strict=True):
            preds.setdefault(uid,['',''])[i]=txt.strip() if txt.strip() in list('ABCD') else '?'
        print(tag,start+len(batch),flush=True)
    (R/(tag+'.json')).write_text(json.dumps(preds,sort_keys=True,indent=1)+'\n')

def evaluate():
    from score_external import merge
    raw={tag:json.loads((R/(tag+'.json')).read_text()) for tag in engines}
    examples=list(cohort())
    if len(examples)!=96 or any(set(x)!={r[0] for r in examples} for x in raw.values()):
        raise ValueError('Missing predictions')
    rows=[]
    for uid,domain,label,_ in examples:
        pairs={k:['?' if c=='D' else c for c in v[uid]] for k,v in raw.items()}
        rows.append((domain,label,pairs,merge(list(pairs.values()))))
    res={'all':metrics(rows)}
    for key in labels+['econ','finance']:
        res[key]=metrics([r for r in rows if key in r[:2]])
    a=res['all']
    res['explicit_abstentions']={tag:sum(p.count('D') for p in v.values()) for tag,v in raw.items()}
    res['meets_screen']=a['coverage']>=.7 and (a['accuracy'] or 0)>=.9 and min(res[k]['correct_share'] for k in labels)>=.75
    res['autonomous_publication']=False
    return res

if __name__=='__main__':
    if sys.argv[1]=='score':
        (R/'results.json').write_text(json.dumps(evaluate(),indent=2)+'\n')
    else:run(sys.argv[1])
