"""Recompute selected tables and compare US savings instruments. No LLM verdicts."""
import json,subprocess,sys,re,zipfile,io,hashlib,math,statistics as st
import pandas as pd
from extensions import A,D,prices,source,check,summary,plan as earlier

def plan():
    path=A/'saver-plan.json'
    digest=subprocess.check_output([sys.executable,'.tools/spec/scripts/canonical_hash.py',str(path)],text=True)
    check(digest.strip()==path.with_suffix('.sha256').read_text().strip(),'Plan changed')
    return json.loads(path.read_text())

def pdf(name,p):
    data=source(name+'.pdf',p['sha256']).read()
    text=subprocess.check_output(['pdftotext','-layout','-','-'],input=data).decode()
    return text.translate(str.maketrans({'⫹':'+','⫺':'-','−':'-'}))

def price_series(key,p):
    lo,hi=p['window']
    if key=='rf':
        with zipfile.ZipFile(D/'ff.zip') as z:
            rows=z.read(z.namelist()[0]).splitlines(keepends=True)
        lines=[x for x in rows if len(x.split(b',')[0])==6 and
               lo.replace('-','').encode()<=x[:6]<=hi.replace('-','').encode()]
    else:
        lines=[x for x in (D/(key+'.csv')).read_bytes().splitlines(keepends=True)
               if lo.encode()<=x[:7]<=hi.encode()]
    check(hashlib.sha256(b''.join(lines)).hexdigest()==p[key],key+' data changed')
    values={}
    for line in lines:
        d,*v=line.decode().strip().split(',')
        values[pd.Period(d[:4]+'-'+d[4:] if key=='rf' else d,'M')]=float(v[-1])
    s=pd.Series(values)
    check(s.index.equals(pd.period_range(lo,hi,freq='M')) and s.notna().all(),'Alignment')
    return s

def ibond(start,rates):
    issue=max(k for k in rates if k<=str(start))
    a,b=rates[issue]
    check(0<=start.ordinal-pd.Period(issue,'M').ordinal<=5,'Missing vintage')
    return (1+a/200)*math.sqrt(1+b/200)

def savers(p):
    start,end=p['window']
    assets,cpi=prices(earlier()['005'])
    assets=assets.loc[start:end]
    savings=price_series('SNDR',p)
    bills=price_series('rf',p)
    baskets={'all':cpi.loc[start:end],'food':price_series('CPIUFDNS',p),'rent':price_series('CUUR0000SEHA',p)}
    # At month t, savings proxy uses quotes t-12 ... t-1. Bills use realized t-11 ... t.
    gross=assets/assets.shift(12)
    gross['savings']=(1+savings.shift(1)/100).rolling(12).apply(math.prod,raw=True)**(1/12)
    gross['bills']=(1+bills/100).rolling(12).apply(math.prod,raw=True)
    gross=gross.iloc[12:].copy()
    gross['I bond']=[ibond(d-12,p['issue_rates']) for d in gross.index]
    check(gross.shape==(32,6) and (gross>0).all().all(),'Incomplete set')
    results={}
    for name,cost in baskets.items():
        inflation=cost/cost.shift(12)
        returns=100*(gross.div(inflation.loc[gross.index],axis=0)-1)
        results[name]={}
        for key,s in returns.items():
            v=summary(s)
            v['december']={str(i):float(x) for i,x in s.items() if i.month==12}
            if key in ('gold','BTC'):v['after_costs']=summary(100*((1+s/100)*.99*.995-1))
            results[name][key]=v
    return dict(cash_after_35=100/1.02**35,baskets=results)

def values(s,n):
    return [float(x) for x in s.split()[-n:]]
def households(p):
    txt=pdf('ds',p)
    first=txt.split('TABLE 1\n')[1].split('Note.—')[0]
    parts=[values(l,6) for l in first.splitlines() if l.strip().startswith(('Short-term','Bonds','Mortgages','Equity','Total NNP'))]
    check(len(parts)==20,'Table 1 shape')
    table=txt.split('TABLE 3\n')[1].split('Note.—')[0]
    targets=[values(l,6) for l in table.splitlines() if l.strip().startswith(('≤','36','46','56','66','1 75','> 75'))]
    check(len(targets)==6,'Table 3 shape')
    shock=math.expm1(-.5)
    records=[]
    for k,name in enumerate(['all','poor','middle','rich']):
        block=parts[k*5:k*5+5]
        for i,age in enumerate(['≤35','36–45','46–55','56–65','66–75','>75']):
            nnp=block[4][i]
            row=dict(group=name,age=age,component_gap=sum(a[i] for a in block[:4])-nnp,net_position=nnp)
            if k:
                full,index=targets[i][2*k-2:2*k]
                row.update(printed=full,indexing=index,computed=nnp*shock,mirror=nnp*math.expm1(.5),
                    within_bound=abs(nnp*shock-full)<=.05*(1+abs(shock))+1e-9)
            records.append(row)
    second=txt.split('TABLE 2\n')[1].split('Note.—')[0]
    checks=[]
    for l in second.splitlines():
        if l.strip().startswith(('1989','2001')):
            x=values(l,10)
            for i,name in enumerate(('surprise','indexing')):
                checks.append(dict(year=l.split()[0],case=name,net=x[4+i],from_parts=x[6+i]+x[8+i]))
    check(len(checks)==4,'Table 2 shape')
    return dict(groups=records,offsets=checks,matched=sum(r.get('within_bound',False) for r in records),
                max_component_gap=max(abs(r['component_gap']) for r in records))

def count(token,n):
    tol=.05 if '.' in token else .5
    candidates=[i for i in range(n+1) if abs(100*i/n-float(token))<=tol+1e-8]
    check(len(candidates)==1,'Ambiguous rounding')
    return candidates[0]

def debt(p):
    txt=pdf('rs',p)
    t2=txt.split('Table 2. Incidence and Magnitude')[1].split('Notes:')[0]
    t3=txt.split('Table 3. Incidence of Liquidation')[1].split('Calculations based')[0]
    t4=txt.split('Table 4. Inflation Surprises and Liquidation Years')[1].split('Notes:')[0]
    # Balanced panels with three complete blocks. Italy has a footnote on the start year.
    rows={}
    for name in ['Australia','Japan','United Kingdom','United States','Argentina','South Africa','Sweden']:
        a=next(l for l in t2.splitlines() if name in l and '1945-1980' in l).split('1945-1980')[1].split()
        b=next(l for l in t3.splitlines() if '1945-1980' in l and (name in l or
                 (name=='United Kingdom' and l.strip().startswith('1945-1980')))).split('1945-1980')[1].split()
        check(a[0]==b[0] and len(b)==4,'Full column mismatch')
        blocks=[count(v,12) for v in b[1:]]
        rows[name]=dict(full=count(b[0],36),blocks=blocks,sum=sum(blocks))
    shares=[values(l,4) for l in t4.splitlines() if re.search(r'\d+\s+\d+\s+\d+\s+\d+\s*$',l)]
    check(len(shares)==12,'Surprise rows')
    j=pd.read_stata(source('jst.dta',earlier()['004']['sha256']))
    j=j[(j.iso=='USA') & j.year.between(1944,1980)].sort_values('year').set_index('year')
    check(list(j.index)==list(range(1944,1981)),'Date gap')
    results={}
    for k in ('bond_tr','bill_rate'):
        real=((1+j[k])/(j.cpi/j.cpi.shift())-1).iloc[1:]
        check(real.notna().all() and (real>-1).all(),'Bad return data')
        results[k]={}
        for lo,hi in [(1945,1980),(1945,1956),(1957,1968),(1969,1980),(1947,1980)]:
            s=real.loc[lo:hi]
            results[k][f'{lo}-{hi}']=dict(years=len(s),negative=int((s<0).sum()),annualized=100*(math.prod(1+s)**(1/len(s))-1))
    # Exploratory identity using endpoints. This is not a causal decomposition.
    first,last=j.loc[1945],j.loc[1980]
    ratio=float(last.debtgdp/first.debtgdp)
    income=float(last.gdp/first.gdp)
    prices_growth=float(last.cpi/first.cpi)
    bridge=dict(initial_pct=float(first.debtgdp)*100,final_pct=float(last.debtgdp)*100,
                nominal_debt_multiple=ratio*income,nominal_gdp_multiple=income,
                cpi_multiple=prices_growth,gdp_over_cpi_multiple=income/prices_growth)
    return dict(exploratory_US=bridge,counts=rows,table4_means=[st.mean(col) for col in zip(*shares)],us=results)
if __name__=='__main__':
    p=plan()
    for k,fn in [('007',households),('008',debt),('006',savers)]:
        result=fn(p[k])
        (A/(k+'.json')).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        print(k,'done',flush=True)
