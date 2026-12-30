"""Recompute the two extensions from pinned R6 and US asset inputs."""
import json
import numpy as np
import pandas as pd
from extensions import A, check, source, prices, fit, absorb

def inputs():
    p=json.loads((A/'next-plan.json').read_text())
    j=pd.read_stata(source('jst.dta',p['004']['sha256'])).sort_values(['iso','year'])
    j.year=j.year.astype(int)
    check(j.iso.nunique()==18 and all(list(d.year)==list(range(1870,2021))
          for _,d in j.groupby('iso')),'Country or year gap')
    return j,prices(p['005'])

def endpoints(j,k,wars=False):
    d=j.copy()
    ok=d.year+k<=2019
    if not wars:
        for lo,hi in [(1914,1919),(1939,1947)]:
            ok &= (d.year+k<lo)|(d.year>hi)
    return d.loc[ok].copy()

def estimate(d,y,x,verify=False):
    g=[pd.factorize(v)[0] for v in (d.iso,d.year)]
    if d.iso.nunique()<5 or d[x].nunique()<2:return None
    v=absorb(d[[x]].to_numpy(dtype=float,copy=True),g)
    if np.linalg.norm(v)<1e-7:return None
    result=fit(d,y,x)
    if verify:
        mat=np.column_stack([d[x],np.ones(len(d)),*[pd.get_dummies(s,drop_first=True,dtype=float)
                                                    for s in (d.iso,d.year)]])
        b=np.linalg.lstsq(mat,d[y].to_numpy(float),rcond=None)[0][0]
        check(abs(b-result['beta'])<1e-7,'Dummy OLS disagrees')
        result['dummy_ols']=float(b)
    return result

def lead(j,col,i):
    return j.groupby('iso')[col].shift(-i)

def growth(j,col,a,b):
    v=lead(j,col,a)
    u=lead(j,col,b)
    return 100/(b-a)*np.log(u.where(u>0)/v.where(v>0))

def crisis(j,a,b):
    return pd.concat([lead(j,'crisisJST',i) for i in range(a,b+1)],axis=1).max(axis=1,skipna=False)

def housing(j):
    j=j.copy()
    j['cheap']=-j.stir
    j['cut']=lead(j,'stir',-1)-j.stir
    for col,a,b,k in [('tmort',0,3,'loans'),('hpnom',0,3,'boom'),('hpnom',3,6,'later')]:
        j[k]=growth(j,col,a,b)-growth(j,'cpi',a,b)
    j['early']=crisis(j,1,3)
    j['bust']=100*crisis(j,4,6)
    d=endpoints(j,6).dropna(subset=['cheap','loans','boom','later','early','bust'])
    def summarize(f,x='cheap',verify=False):
        return dict(n=len(f),countries=sorted(f.iso.unique()),events=int(f.bust.sum()/100),
                    rate={y:estimate(f,y,x,verify) for y in ['loans','boom','later','bust']},
                    lending={y:estimate(f,y,'loans',verify) for y in ['later','bust']})
    return dict(main=summarize(d,verify=True),
                quiet=summarize(d[(d.early==0)&(d.crisisJST==0)]),
                early=summarize(d[d.year+6<1914]),modern=summarize(d[d.year>1947]),
                cut=summarize(d[~d.year.isin([1920,1948])].dropna(subset=['cut']),'cut'))

def blocks(j,shift=0,wars=False):
    j=j.copy()
    j['inflation']=growth(j,'cpi',0,5)
    j['growth']=growth(j,'rgdpmad',0,5)
    j['crisis']=crisis(j,1,5)
    j['shrink']=100*(j.growth<0).astype(int)
    d=endpoints(j,5,wars).dropna(subset=['inflation','growth'])
    return d[(d.year-1870)%5==shift]

def summarize(d,threshold=0,verify=False):
    d=d.copy()
    d['fall']=(d.inflation<threshold).astype(int)
    def group(f):
        return dict(n=len(f),countries=f.iso.nunique(),contractions=int(f.shrink.sum()/100),
                    growth=float(f.growth.mean()) if len(f) else None,
                    risk=float(f.shrink.mean()) if len(f) else None)
    return dict(below=group(d[d.fall==1]),other=group(d[d.fall==0]),
                output=estimate(d,'growth','fall',verify),risk=estimate(d,'shrink','fall',verify))

def deflation(j):
    d=blocks(j)
    return dict(main=summarize(d,verify=True),
                outside=summarize(d[(d.year+5<1929)|(d.year>1939)]),
                early=summarize(d[d.year+5<1914]),modern=summarize(d[d.year>1947]),
                wars=summarize(blocks(j,wars=True)),deep=summarize(d,-1),
                crisis=summarize(d[d.crisis==1]),calm=summarize(d[d.crisis==0]),
                **{'shift'+str(i):summarize(blocks(j,i)) for i in range(1,5)})

def assets(frame):
    nominal,cpi=frame
    nominal=nominal.loc['2015-02':]
    ratios=nominal/nominal.shift(12)
    basket=(1/nominal).mul(cpi.loc[nominal.index],axis=0)
    changes=100*(basket/basket.shift(12)-1)
    check(len(ratios.dropna())==len(changes.dropna())==107,'Window count')
    collateral={k:dict(n=107,lt50=int((v<.5).sum()),lt70=int((v<.7).sum()),
                       worst=float(100*(v.min()-1))) for k,v in ratios.items()}
    basket={k:dict(n=107,cheaper=int((v<0).sum()),median=float(v.median()))
            for k,v in changes.items()}
    return collateral,basket

if __name__=='__main__':
    j,frame=inputs()
    for name,result,comparison in zip(['009','010'],[housing(j),deflation(j)],assets(frame)):
        result['US']=comparison
        (A/(name+'.json')).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        print(name,comparison)
