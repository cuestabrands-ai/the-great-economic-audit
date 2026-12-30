"""Join predictions to external labels only after both runs finish."""
from benchmark import sample,orders,labels,engines
from pathlib import Path
import json,math

def interval(hits,n):
    if n==0: return None
    z=1.95996398454
    p=hits/n
    s=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [(p+z*z/(2*n)+sign*s)/(1+z*z/n) for sign in (-1,1)]

def decode(pair):
    if len(pair)!=2 or any(c not in ('A','B','C','?') for c in pair):
        raise ValueError('Malformed response')
    return [o[ord(c)-65] if c!='?' else '?' for c,o in zip(pair,orders)]

def merge(predictions):
    if len(predictions)!=2: raise ValueError('Two reviewers required')
    votes=[v for pair in predictions for v in decode(pair)]
    return votes[0] if len(set(votes))==1 and votes[0]!='?' else 'abstain'

def metrics(rows):
    n=len(rows)
    accepted=sum(dec!='abstain' for domain,key,pairs,dec in rows)
    hits=sum(dec==key for domain,key,pairs,dec in rows)
    summary=dict(n=n,accepted=accepted,hits=hits,coverage=accepted/n,coverage_ci=interval(accepted,n),
                 accuracy=hits/accepted if accepted else None,accuracy_ci=interval(hits,accepted),
                 correct_share=hits/n,models={})
    for tag in engines:
        pairs=[(decode(v[tag]),key) for domain,key,v,dec in rows]
        summary['models'][tag]=dict(correct_choices=sum(v==k for p,k in pairs for v in p),
            valid=sum(v!='?' for p,k in pairs for v in p),
            same=sum(a==b!='?' for (a,b),k in pairs),both_right=sum(a==b==k for (a,b),k in pairs))
    return summary

def evaluate():
    raw={tag:json.loads(Path('validation/'+tag+'.json').read_text()) for tag in engines}
    cohort=list(sample())
    if not all(set(v)=={r[0] for r in cohort} and len(v)==96 for v in raw.values()):
        raise ValueError('Cohort incomplete')
    rows=[]
    for uid,d,k,_ in cohort:
        v={tag:pred[uid] for tag,pred in raw.items()}
        rows.append((d,k,v,merge(list(v.values()))))
    result={'all':metrics(rows)}
    for label in labels+['finance','econ']:
        result[label]=metrics([r for r in rows if label in r[:2]])
    m=result['all']
    result['meets_screen']=m['coverage']>=.7 and (m['accuracy'] or 0)>=.9 and all(result[k]['correct_share']>=.75 for k in labels)
    return result
if __name__=='__main__':
    out=evaluate()
    Path('validation/results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['all'])
