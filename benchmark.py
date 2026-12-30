"""Score an externally labelled benchmark without sending labels to models."""
import hashlib,json,os,sys
from pathlib import Path
from reviewers import models
from statistics import NormalDist
engines={'4B':models['upgrade'],'7B':('Qwen2.5-7B-Instruct-4bit','c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed')}
files={'econ':'e33b420b2312d5ea8d03d5ad3df811811a1d3690dfae59b2e6b793506b434289',
       'finance':'5cf78301915fff7e6f1440a7150daf8304c7b5fce610175fb174bd8360734eed'}
labels=['+','-','None']
orders=[labels,labels[1:]+labels[:1]]
names={'+':'positive','-':'negative','None':'no statistically significant effect'}
def sha(b):
    return hashlib.sha256(b).hexdigest()
def sample():
    seen=set()
    for domain,digest in files.items():
        raw=Path(f'.tools/v3/econ/data/tasks/task1_{domain}.jsonl').read_bytes()
        if sha(raw)!=digest: raise ValueError('Dataset mismatch')
        entries=sorted(raw.splitlines(),key=lambda x:sha(b'GEA-004-005-v1'+x))
        for sign in labels:
            count=0
            for line in entries:
                row=json.loads(line)
                if row['paper_id'] in seen or row['sign']!=sign: continue
                seen.add(row['paper_id'])
                yield sha(line)[:20],domain,sign,{k:row[k] for k in ('context','treatment','outcome')}
                count+=1
                if count==16: break
            if count!=16: raise ValueError('Incomplete stratum')
def prompt(e,order):
    options=' '.join(letter+'. '+names[v] for letter,v in zip('ABC',order))
    return ('You are an empirical economics referee. Predict the reported direction of the effect '
            'of the treatment on the outcome in this context. A null effect is possible. '
            'Respond with just one letter.\n'+json.dumps(e,ensure_ascii=False)+'\n'+options+'\nAnswer:')
def run(tag):
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from mlx_lm import load,batch_generate
    from mlx_lm.sample_utils import make_sampler
    name,rev=engines[tag]
    model,tok=load(str(Path('.tools/hf/hub')/('models--mlx-community--'+name)/'snapshots'/rev))
    jobs=[(uid,i,tok.apply_chat_template([dict(role='user',content=prompt(e,o))],tokenize=True,
          add_generation_prompt=True,enable_thinking=False)) for uid,_,_,e in sample() for i,o in enumerate(orders)]
    jobs.sort(key=lambda j:len(j[2]))
    path=Path('validation')/(tag+'.json')
    preds={}
    for start in range(0,len(jobs),8):
        batch=jobs[start:start+8]
        out=batch_generate(model,tok,[j[2] for j in batch],max_tokens=1,sampler=make_sampler(temp=0))
        for (uid,i,_),txt in zip(batch,out.texts,strict=True):
            preds.setdefault(uid,['',''])[i]=txt.strip() if txt.strip() in list('ABC') else '?'
        print(tag,start+len(batch),flush=True)
    path.write_text(json.dumps(preds,sort_keys=True,indent=1)+'\n')
if __name__=='__main__':
    run(sys.argv[1])
