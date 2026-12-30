"""Second disjoint diagnostic. Rotate all four semantic labels, including abstention."""
from evidence_review import abstracts,source,files,sample,cohort,sha,engines,labels,orders,metrics
from score_external import merge
from pathlib import Path
import json,os,sys,re
R=Path('validation/v3')
layouts=[['+','-','None','unknown'],['None','unknown','-','+']]
choices={'+':'positive','-':'negative','None':'no significant effect','unknown':'cannot tell'}
def passages(row,abstract):
    def words(x):
        return {s[:6] for s in re.findall('[a-z]{3,}',x.lower()) if s not in 'this that and the for are with from into than their based'.split()}
    t,o=words(row['treatment']),words(row['outcome'])
    def rank(s):
        v=words(s)
        return (len(t&v)/max(len(t),1)+len(o&v)/max(len(o),1)
                +.35*bool(re.search('significant|find|increase|decrease|positive|negative|effect|lower|higher',s,re.I)))
    lines=re.split(r'(?<=[.!?]) +',abstract)
    ids=sorted(range(len(lines)),key=lambda i:rank(lines[i]),reverse=True)[:2]
    return ' '.join(lines[i][:340] for i in sorted(ids))

def fresh():
    used={uid for uid,*_ in list(sample())+list(cohort())}
    by_domain={d:(source/f'tasks/task1_{d}.jsonl').read_bytes().splitlines() for d in files}
    excluded={json.loads(line)['paper_id'] for lines in by_domain.values() for line in lines if sha(line)[:20] in used}
    if len(excluded)!=192:raise ValueError('Disjointness check failed')
    data=abstracts()
    for domain,lines in by_domain.items():
        lines.sort(key=lambda l:sha(b'GEA-v3-006-008'+l))
        for sign in labels:
            n=0
            for line in lines:
                r=json.loads(line)
                pid=r['paper_id']
                if pid in excluded or r['sign']!=sign or len(data.get(pid,''))<100:continue
                excluded.add(pid)
                yield sha(line)[:20],domain,sign,(r['treatment'],r['outcome'],passages(r,data[pid]))
                n+=1
                if n==16:break
            if n!=16:raise ValueError('Incomplete stratum')

def question(facts,order):
    t,y,s=facts
    options='\n'.join(k+'. '+choices[v] for k,v in zip('ABCD',order))
    return f"""Research abstract: {s}
What is the reported effect of {t} on {y}?
{options}
Select the most supported option. Reply only with its letter."""
def run(tag):
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from mlx_lm import load,batch_generate
    from mlx_lm.sample_utils import make_sampler
    name,rev=engines[tag]
    model,tok=load(str(Path('.tools/hf/hub')/('models--mlx-community--'+name)/'snapshots'/rev))
    jobs=[(uid,i,tok.apply_chat_template([dict(role='user',content=question(facts,o))],tokenize=True,
          add_generation_prompt=True,enable_thinking=False)) for uid,_,_,facts in fresh() for i,o in enumerate(layouts)]
    jobs.sort(key=lambda j:len(j[2]))
    preds={}
    for start in range(0,len(jobs),8):
        batch=jobs[start:start+8]
        out=batch_generate(model,tok,[j[2] for j in batch],max_tokens=1,sampler=make_sampler(temp=0))
        for (uid,i,_),txt in zip(batch,out.texts,strict=True):
            preds.setdefault(uid,['',''])[i]=txt.strip() if txt.strip() in list('ABCD') else '?'
        print(tag,start+len(batch),flush=True)
    (R/(tag+'.json')).write_text(json.dumps(preds,sort_keys=True,indent=1)+'\n')
def normalize(token,i):
    if token=='?':return '?'
    sign=layouts[i]['ABCD'.index(token)]
    return '?' if sign=='unknown' else 'ABC'[orders[i].index(sign)]
def evaluate():
    raw={tag:json.loads((R/(tag+'.json')).read_text()) for tag in engines}
    cases=list(fresh())
    if len(cases)!=96 or any(set(x)!={c[0] for c in cases} for x in raw.values()):raise ValueError('Incomplete run')
    rows=[]
    for uid,domain,label,_ in cases:
        pairs={k:[normalize(c,i) for i,c in enumerate(v[uid])] for k,v in raw.items()}
        rows.append((domain,label,pairs,merge(list(pairs.values()))))
    res={'all':metrics(rows)}
    for key in labels+['econ','finance']:res[key]=metrics([r for r in rows if key in r[:2]])
    a=res['all']
    res['explicit_abstentions']={tag:sum(c==letter for p in v.values() for c,letter in zip(p,'DB')) for tag,v in raw.items()}
    res['meets_screen']=a['coverage']>=.7 and (a['accuracy'] or 0)>=.9 and min(res[k]['correct_share'] for k in labels)>=.75
    res['autonomous_publication']=False
    return res
if __name__=='__main__':
    if sys.argv[1]=='score':(R/'results.json').write_text(json.dumps(evaluate(),indent=2)+'\n')
    else:run(sys.argv[1])
