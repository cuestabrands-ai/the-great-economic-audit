"""Retrospective two-paper pilot. Run from the repository root."""
import csv, hashlib, json, math, os, statistics as st, subprocess, sys
from pathlib import Path
from typing import TypedDict
os.environ['VERIFY_LIB'] = str(Path('.tools/editor').resolve())
os.environ['LANGSMITH_TRACING'] = 'false'
os.environ['LANGCHAIN_TRACING_V2'] = 'false'
os.environ['MPLCONFIGDIR'] = str(Path('.tools/mpl').resolve())
from langgraph.graph import StateGraph, START, END
from verify import verify_printed

class Case(TypedDict, total=False):
    rows: list
    p: dict
    cells: dict
    sensitivity: dict
    extension: dict
    crosscheck: dict
    verified: bool

def require(test, message):
    if not test:
        raise ValueError(message)

def intake(_):
    digest = subprocess.check_output([sys.executable,'.tools/spec/scripts/canonical_hash.py',
                                      'protocol.json'],text=True).strip()
    require(digest == Path('protocol.sha256').read_text().strip(),'Protocol changed')
    p = json.loads(Path('protocol.json').read_text())
    src = Path('.inputs/data.csv')
    require(hashlib.sha256(src.read_bytes()).hexdigest()==p['csv_sha256'],'Data changed')
    with src.open() as f:
        rows = [(r['Country'],int(r['Year']),float(r['debtgdp']),float(r['dRGDP']))
                for r in csv.DictReader(f)]
    require(len(rows)==len(set((c,y) for c,y,d,g in rows))==1171,'Panel key issue')
    require(all(p['years'][0]<=y<=p['years'][1] and math.isfinite(d) and math.isfinite(g)
                for c,y,d,g in rows),'Invalid year or number')
    return dict(rows=rows,p=p)

def estimate(rows,p,bits):
    omit,skip,equal,typo = map(int,bits)
    groups = {}
    for c,y,d,g in rows:
        if d<=p['cutoff_exclusive'] or (omit and c in p['omit']):
            continue
        if skip and y<=p['skip_through'].get(c,0):
            continue
        if typo and (c,y)==('New Zealand',1951):
            g=p['reported_nz_1951']
        groups.setdefault(c,[]).append(g)
    vals = [g for series in groups.values() for g in series]
    return (st.mean(map(st.mean,groups.values())) if equal else st.mean(vals),
            len(vals),len(groups))

def reconstruct(s):
    cells={}
    for bits,token in s['p']['targets'].items():
        v,n,k=estimate(s['rows'],s['p'],bits)
        ok,leg,detail=verify_printed(v,token,1)
        cells[bits]=dict(computed=v,printed=token,years=n,countries=k,
                         within_tolerance=abs(v-float(token))<=s['p']['tolerance_pp'],
                         editor_match=ok,editor_rule=leg,detail=detail)
    return dict(cells=cells)

def vary(s):
    rows,p=s['rows'],s['p']
    out={}
    for t in p['sensitivity_cutoffs']:
        high=[g for c,y,d,g in rows if d>t]
        low=[g for c,y,d,g in rows if d<=t]
        out[str(t)]=dict(above=st.mean(high),other=st.mean(low),n=len(high))
    if p['drop_one_country']:
        out['leave_out']={name:estimate([r for r in rows if r[0]!=name],p,'0000')[0]
                          for name in sorted({c for c,y,d,g in rows if d>p['cutoff_exclusive']})}
    return dict(sensitivity=out)

def independently_check(s):
    import pandas as pd
    df=pd.read_csv('.inputs/data.csv')
    high=df[df.debtgdp>90].copy()
    new=high.dRGDP.mean()
    original=high[~high.Country.isin(['Australia','Austria','Belgium','Canada','Denmark'])]
    original=original[~((original.Country=='New Zealand') & (original.Year<1950))]
    means=original.groupby('Country').dRGDP.mean()
    means.loc['New Zealand']=-7.9
    return dict(crosscheck={'0000':float(new),'1111':float(means.mean())})

def econometrics(s):
    import pyfixest as pf
    import pandas as pd
    df=pd.DataFrame(s['rows'],columns=['country','year','debt','growth'])
    df['high']=(df.debt>s['p']['cutoff_exclusive']).astype(int)
    fit=pf.feols('growth ~ high | country + year',data=df,vcov={'CRV1':'country'})
    return dict(extension=dict(beta=float(fit.coef()['high']),se=float(fit.se()['high']),
                               n=len(df),clusters=df.country.nunique()))

def reconcile(s):
    require(set(s['cells'])==set(s['p']['targets']),'Missing specification')
    for key,val in s['crosscheck'].items():
        require(abs(val-s['cells'][key]['computed'])<1e-10,'Implementations disagree')
    return dict(verified=True)

def run():
    graph=StateGraph(Case)
    graph.add_node('intake',intake)
    graph.add_edge(START,'intake')
    workers=[reconstruct,independently_check,vary,econometrics]
    for worker in workers:
        graph.add_node(worker.__name__,worker)
        graph.add_edge('intake',worker.__name__)
    graph.add_node('reconcile',reconcile)
    graph.add_edge([w.__name__ for w in workers],'reconcile')
    graph.add_edge('reconcile',END)
    state=graph.compile().invoke({})
    del state['rows']
    Path('results.json').write_text(json.dumps(state,indent=2,allow_nan=False)+'\n')
    for key,v in state['cells'].items():
        print(key,v['printed'],round(v['computed'],5),v['years'],v['countries'],v['editor_match'])
    print(state['sensitivity'],state['extension'])

if __name__=='__main__':
    run()
