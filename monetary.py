"""Two narrow checks of published evidence. Run from the repository root."""
import csv, hashlib, json, re, statistics, subprocess, sys
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
from scipy.stats import spearmanr
from audit import require
from langgraph.graph import START, END, StateGraph
from typing import TypedDict

root=Path('audits')

def protocol():
    digest=subprocess.check_output([sys.executable,'.tools/spec/scripts/canonical_hash.py',
                                    'audits/plan.json'],text=True).strip()
    require(digest==(root/'plan.sha256').read_text().strip(),'Protocol digest mismatch')
    return json.loads((root/'plan.json').read_text())

def checked(path,p):
    require(hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256'],'Source hash mismatch')

def dots(p):
    pdf=Path('.inputs/money.pdf')
    checked(pdf,p)
    page=str(p['page'])
    svg=subprocess.check_output(['pdftocairo','-f',page,'-l',page,'-svg',str(pdf),'-'])
    xy=[]
    for node in ET.fromstring(svg).iter('{http://www.w3.org/2000/svg}path'):
        d=node.get('d','')
        if node.get('fill')!='rgb(0%, 0%, 0%)' or d.count('C')!=4:
            continue
        v=np.array(re.findall(r'-?\d+(?:\.\d+)?',d),float).reshape(-1,2)
        require(node.get('transform','').startswith('matrix(1, 0, 0, -1,') and
                np.all((np.ptp(v,axis=0)>1.5)&(np.ptp(v,axis=0)<1.8)),'Unexpected glyph')
        xy.append((v.min(axis=0)+v.max(axis=0))/2)
    require(len(xy)==p['n'],'Expected 110 dots. Check Poppler version.')
    return np.array(xy)

def money(s):
    p=s['plan']['002']
    pts=dots(p)
    def corr(a):
        return float(np.corrcoef(a.T)[0,1])
    r=corr(pts)
    require(abs(r-statistics.correlation(*pts.T))<1e-12,'Correlation disagreement')
    loo=[corr(np.delete(pts,i,0)) for i in range(len(pts))]
    return {'money':dict(n=len(pts),pearson=r,target=p['r'],within_chart_tolerance=abs(r-p['r'])<=p['chart_tolerance'],
        spearman=float(spearmanr(*pts.T).statistic),without_top5=corr(pts[pts[:,0].argsort()[:-5]]),
        leave_one_range=[min(loo),max(loo)])}

def gold(s):
    p=s['plan']['003']
    path=root/'gold.csv'
    checked(path,p)
    with path.open() as f:
        rows=list(csv.DictReader(f))
    require(len(set(r['country'] for r in rows))==len(rows)==17,'Bad country keys')
    years=list(range(1930,1937))
    groups={}
    averages={}
    for k,n in [('exit',14),('stay',3)]:
        a=np.array([[int(row[str(y)]) for y in years] for row in rows if row['group']==k])
        require(a.shape==(n,7),'Bad group')
        groups[k]=a
        averages[k]=a.mean(axis=0)
    gaps=averages['exit']-averages['stay']
    def difference(a,b):
        return float(a[:,2:6].sum(axis=1).mean()-b[:,2:6].sum(axis=1).mean())
    a,b=groups['exit'],groups['stay']
    loo=[difference(np.delete(a,i,0),b) for i in range(14)]+[difference(a,np.delete(b,i,0)) for i in range(3)]
    error=np.concatenate([abs(averages[k]-p[k]) for k in groups])
    return {'gold':dict(years=years,means={k:v.tolist() for k,v in averages.items()},
             gaps=gaps.tolist(),cumulative_gap=difference(a,b),leave_one_range=[min(loo),max(loo)],
             max_error=float(max(error)),within_half=int(sum(error<=0.5+1e-10)),
             within_bound=int(sum(error<=p['rounding_bound']+1e-10)))}

class State(TypedDict,total=False):
    plan:dict
    money:dict
    gold:dict

def main():
    graph=StateGraph(State)
    for worker in (money,gold):
        graph.add_node(worker.__name__,worker)
        graph.add_edge(START,worker.__name__)
        graph.add_edge(worker.__name__,END)
    result=graph.compile().invoke({'plan':protocol()})
    result.pop('plan')
    (root/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(result)
if __name__=='__main__':
    main()
