"""Independent numerical cross-check of 006 using a monthly ledger with decimal factors."""
import json,zipfile,math,statistics as st
from decimal import Decimal as Dec
from pathlib import Path
from crosscheck import fred,gold

def verify006():
    r=json.loads(Path('audits/006.json').read_text())
    names=['USD','savings','bills','I bond','BTC','gold']
    baskets={'all':fred('cpi'),'food':fred('CPIUFDNS'),'rent':fred('CUUR0000SEHA')}
    assets={'gold':gold(),'BTC':fred('btc')}
    months=sorted(m for m in baskets['all'] if '2021-05'<=m<='2024-12')
    rates=fred('SNDR')
    with zipfile.ZipFile('.inputs/ff.zip') as f:
        ff={s[:4]+'-'+s[4:6]:Dec(s.split(',')[-1].strip()) for s in
            f.read(f.namelist()[0]).decode('latin1').splitlines() if len(s)>6 and s[6]==',' and s[:6].isdigit()}
    # Cross-read the six issue cohorts as half-year factors from Treasury's chart.
    first=[1.0177,1.0356,1.0481,1.03445,1.0215,1.02635]
    second=[1.0356,1.0481,1.0324,1.01895,1.0243,1.0214]
    checks=0
    def same(a,b):
        nonlocal checks
        if not math.isclose(a,b,abs_tol=1e-8):raise ValueError((a,b))
        checks+=1
    for basket,cpi in baskets.items():
        values={k:[] for k in names}
        for i,m in enumerate(months[:-12]):
            end=months[i+12]
            gross={'USD':1,'savings':1,'bills':Dec(1),'I bond':first[i//6]*second[i//6]**.5}
            for j in range(i,i+12):
                gross['bills']*=1+ff[months[j+1]]/100
                gross['savings']*=math.exp(math.log1p(rates[months[j]]/100)/12)
            for k,prices in assets.items():gross[k]=prices[end]/prices[m]
            for k in names:
                v=(float(gross[k])*cpi[m]/cpi[end]-1)*100
                values[k].append(v)
                if m.endswith('-12'):same(v,r['baskets'][basket][k]['december'][end])
        for k,x in values.items():
            wanted=r['baskets'][basket][k]
            for key,v in [('n',len(x)),('loss',sum(y<0 for y in x)),('median',st.median(x)),('worst',min(x))]:
                same(v,wanted[key])
    return checks
if __name__=='__main__':print(verify006(),'summary checks passed')
