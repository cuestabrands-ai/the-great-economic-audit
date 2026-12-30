"""Independently rebuild common-sample row counts by year keys, without pandas shifts."""
import math,json
from cycles import inputs,A,check

def verify(j,frame):
    data={(r.iso,r.year):r for r in j.itertuples()}
    years=set(range(1870,2020))-set(range(1914,1920))-set(range(1939,1948))
    N=events=0
    cells=[[0,0],[0,0]]
    for (iso,t),r in data.items():
        if all(y in years for y in range(t,t+7)):
            w=[data[iso,y] for y in range(t,t+7)]
            if (all(x>0 for i in [0,3,6] for x in [w[i].cpi,w[i].hpnom])
                and min(w[0].tmort,w[3].tmort)>0 and w[3].tmort>0
                and math.isfinite(r.stir) and all(x.crisisJST in [0,1] for x in w[1:])):
                N+=1
                events+=int(any(x.crisisJST for x in w[4:]))
        if t%5==0 and all(y in years for y in range(t,t+6)):
            end=data[iso,t+5]
            if all(x>0 for x in [r.cpi,r.rgdpmad,end.cpi,end.rgdpmad]):
                cells[int(end.cpi<r.cpi)][int(end.rgdpmad<r.rgdpmad)]+=1
    a,b=[json.loads((A/(k+'.json')).read_text()) for k in ['009','010']]
    check((N,events)==(a['main']['n'],a['main']['events']),'Housing sample')
    for i,key in enumerate(['other','below']):
        g=b['main'][key]
        check(cells[i]==[g['n']-g['contractions'],g['contractions']],'Output counts')
    nominal,cpi=frame
    for k in nominal:
        v=list(nominal[k].loc['2015-02':])
        p=list(cpi.loc['2015-02':])
        for ltv in [50,70]:
            n=sum(100*v[i]<ltv*v[i-12] for i in range(12,len(v)))
            check(n==a['US'][k]['lt'+str(ltv)],'Collateral')
        n=sum(v[i]*p[i-12]>p[i]*v[i-12] for i in range(12,len(v)))
        check(n==b['US'][k]['cheaper'],'Basket')
    return N,events,cells

if __name__=='__main__':
    print(verify(*inputs()))
