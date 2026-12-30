"""Scoped empirical extensions. Derived statistics only. See audits/next-plan.json."""
from pathlib import Path
import json,sys,hashlib,subprocess,io
import numpy as np
import pandas as pd
from scipy.stats import t
D=Path('.inputs')
A=Path('audits')
def check(x,msg):
    if not x: raise ValueError(msg)
def plan():
    h=subprocess.check_output([sys.executable,'.tools/spec/scripts/canonical_hash.py','audits/next-plan.json'],text=True)
    check(h.strip()==(A/'next-plan.sha256').read_text().strip(),'Protocol mismatch')
    return json.loads((A/'next-plan.json').read_text())
def source(name,digest):
    data=(D/name).read_bytes()
    check(hashlib.sha256(data).hexdigest()==digest,name+' changed')
    return io.BytesIO(data)

def absorb(a,groups):
    x=a.copy()
    for _ in range(300):
        prev=x.copy()
        for codes in groups:
            counts=np.bincount(codes)
            for col in x.T:
                col-=(np.bincount(codes,weights=col)/counts)[codes]
        if np.max(np.abs(x-prev))<1e-10: return x
    raise ValueError('Absorption failed')

def fit(d,out='crisisJST',exposure='growth',time=True):
    d=d.dropna(subset=[out,exposure])
    grp=pd.factorize(d.iso)[0]
    groups=[grp]+([pd.factorize(d.year)[0]] if time else [])
    x,y=absorb(d[[exposure,out]].to_numpy(dtype=float,copy=True),groups).T
    n=len(x)
    g=len(set(grp))
    k=sum(len(set(z)) for z in groups)-len(groups)+2
    b=x@y/(x@x)
    scores=np.bincount(grp,weights=x*(y-b*x))
    se=np.sqrt((scores@scores)*g/(g-1)*(n-1)/(n-k))/(x@x)
    delta=t.ppf(.975,g-1)*se
    return dict(beta=float(b),se=float(se),ci=[float(b-delta),float(b+delta)],n=n,clusters=g)

def panel(p):
    j=pd.read_stata(source('jst.dta',p['sha256'])).sort_values(['iso','year']).copy()
    check(j.iso.nunique()==18 and not j.duplicated(['iso','year']).any(),'Country keys')
    j.year=j.year.astype(int)
    j=j[j.year.between(*p['window'])].copy()
    for lo,hi in p['exclude']: j=j[~j.year.between(lo,hi)].copy()
    j['loans']=j.tloans.where(j.tloans>0)/j.cpi.where(j.cpi>0)
    group=j.groupby('iso')
    def lag(col,k): return group[col].shift(k)
    j['growth']=20*np.log(lag('loans',1)/lag('loans',6))
    j['rate']=lag('stir',6)
    j['build']=100*(lag('iy',1)-lag('iy',6))
    j['unwind']=(100*(lag('iy',-2)-lag('iy',1))).where(lag('year',-2)==j.year+2)
    continuous=lag('year',6)==j.year-6
    j=j[continuous].dropna(subset=['growth','crisisJST']).copy()
    for key in ['crisisJST','crisisJST_old']:
        check(set(j[key].dropna())<={0,1},'Indicator coding')
        j[key]=100*j[key]
    return j

def credit(p):
    j=panel(p)
    m=fit(j)
    # Independent calculation with explicit indicator columns and dense least squares.
    z=pd.get_dummies(j[['iso','year']].astype(str),columns=['iso','year'],drop_first=True,dtype=float)
    alt=np.linalg.lstsq(np.column_stack([j.growth,np.ones(len(j)),z]),j.crisisJST,rcond=None)
    check(alt[2]==z.shape[1]+2 and abs(alt[0][0]-m['beta'])<1e-8,'Fixed effects check failed')
    loo={c:fit(j[j.iso!=c])['beta'] for c in sorted(j.iso.unique())}
    quart=[]
    for _,d in j.groupby(pd.qcut(j.growth,4,labels=False)):
        quart.append(dict(n=len(d),crises=int(d.crisisJST.sum()/100),rate=float(d.crisisJST.mean())))
    return dict(main=m,crises=int(j.crisisJST.sum()/100),country_only=fit(j,time=False),
        post1950=fit(j[j.year>1950]),pre2007=fit(j[j.year<2007]),old=fit(j,'crisisJST_old'),
        rate=fit(j,'growth','rate'),build=fit(j,'build'),unwind=fit(j,'unwind'),
        quartiles=quart,leave_out=loo)

def prices(p):
    start,end=p['window']
    months=pd.period_range(start,end,freq='M')
    def fred(name):
        lines=(D/(name+'.csv')).read_bytes().splitlines(keepends=True)
        selected=b''.join(x for x in lines if start.encode()<=x[:7]<=end.encode())
        check(hashlib.sha256(selected).hexdigest()==p[name+'_digest'],name+' changed')
        frame=pd.read_csv(io.BytesIO(selected),header=None,names=['date','v'],parse_dates=['date'],index_col=0)
        check(frame.index.is_unique and (frame.v.dropna()>0).all(),'Bad FRED rows')
        if name=='btc':
            check(frame.index.equals(pd.date_range(months[0].start_time,months[-1].end_time.normalize())),'BTC date gap')
            missing=frame.v.isna().groupby(frame.index.to_period('M')).sum()
            check({str(k):int(v) for k,v in missing.items() if v}==
                  {'2014-12':22,'2015-01':12,'2020-09':1},'Changed coverage')
        else: check(len(frame)==len(months) and frame.v.notna().all(),'CPI dates')
        return frame.v.groupby(frame.index.to_period('M')).mean()
    cpi=fred('cpi')
    gold=pd.read_excel(source('pink.xlsx',p['sha256']),sheet_name='Monthly Prices',header=None)
    cols=np.where(gold.iloc[4].values=='Gold')[0]
    check(len(cols)==1,'Gold header')
    g=gold.iloc[6:,cols[0]].astype(float)
    g.index=pd.PeriodIndex(gold.iloc[6:,0].astype(str).str.replace('M','-'),freq='M')
    nominal=pd.DataFrame(dict(BTC=fred('btc'),gold=g,USD=1.),index=months)
    check((nominal>0).all().all() and cpi.index.equals(months),'Alignment')
    return nominal,cpi

def summary(s):
    return dict(n=len(s),loss=int((s<0).sum()),median=float(s.median()),worst=float(s.min()))

def measures(p,nominal,cpi):
    real=nominal.div(cpi,axis=0)
    infl=cpi.pct_change(12,fill_method=None)
    out={}
    for asset,s in real.items():
        ret=lambda h:100*(s/s.shift(h)-1)
        yearly=ret(12).dropna()
        dd=100*(s/s.cummax()-1)
        end=dd.idxmin()
        out[asset]=dict(rolling={str(h):summary(ret(h).dropna()) for h in p['horizons']},
            calendar={str(k.year):float(v) for k,v in yearly.items() if k.month==12},
            high=summary(yearly[infl.loc[yearly.index]>=.04]),low=summary(yearly[infl.loc[yearly.index]<.04]),
            drawdown=float(dd.min()),peak=str(s.loc[:end].idxmax()),trough=str(end),
            cagr={start:float(100*((s.iloc[-1]/s.loc[start])**(12/(len(s.loc[start:])-1))-1)) for start in (str(s.index[0]),'2019-12')},
            corr=float(np.log(nominal[asset]).diff().corr(np.log(cpi).diff())) if asset!='USD' else None)
    return out

def purchasing(p):
    nominal,cpi=prices(p)
    return {'planned':measures(p,nominal,cpi),
            'coverage_check':measures(p,nominal.loc['2015-02':],cpi.loc['2015-02':])}

if __name__=='__main__':
    p=plan()
    for key,func in [('004',credit),('005',purchasing)]:
        data=func(p[key])
        (A/(key+'.json')).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
        print(key,'done',flush=True)
