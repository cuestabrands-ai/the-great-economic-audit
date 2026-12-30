"""Second implementation of 005. No pandas, NumPy, openpyxl or shared transformations."""
import csv,json,zipfile,math,statistics as st
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

def fred(name):
    groups=defaultdict(list)
    with open('.inputs/'+name+'.csv') as f:
        rows=csv.reader(f)
        next(rows)
        for day,num in rows:
            if num: groups[day[:7]].append(float(num))
    return {k:st.fmean(v) for k,v in groups.items()}

def gold():
    values={}
    tag='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    with zipfile.ZipFile('.inputs/pink.xlsx') as z:
        strings=[''.join(el.itertext()) for el in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        with z.open('xl/worksheets/sheet2.xml') as f:
            for _,row in ET.iterparse(f):
                if row.tag!=tag+'row': continue
                if int(row.get('r'))>=7:
                    cells={c.get('r').rstrip('0123456789'):c for c in row.findall(tag+'c')}
                    if 'A' in cells and 'BR' in cells:
                        month=cells['A'].findtext(tag+'v')
                        val=cells['BR'].findtext(tag+'v')
                        if month and val:
                            date=strings[int(month)] if cells['A'].get('t')=='s' else month
                            values[date.replace('M','-')]=float(val)
                row.clear()
    return values

def verify():
    reported=json.loads(Path('audits/005.json').read_text())
    prices={'BTC':fred('btc'),'gold':gold()}
    cpi=fred('cpi')
    checks=0
    def compare(actual,expected):
        nonlocal checks
        if not math.isclose(actual,expected,rel_tol=1e-9,abs_tol=1e-9):
            raise ValueError((actual,expected))
        checks+=1
    for variant,start in [('planned','2014-12'),('coverage_check','2015-02')]:
        months=sorted(m for m in cpi if start<=m<='2024-12')
        for asset,r in reported[variant].items():
            def price(m): return 1 if asset=='USD' else prices[asset][m]
            def growth(i,j):
                return 100*(price(j)*cpi[i]/(price(i)*cpi[j])-1)
            def compare_summary(xs,s):
                compare(len(xs),s['n'])
                compare(sum(x<0 for x in xs),s['loss'])
                compare(st.median(xs),s['median'])
                compare(min(xs),s['worst'])
            for h in [1,12,36,60]:
                compare_summary([growth(i,j) for i,j in zip(months,months[h:])],r['rolling'][str(h)])
            for condition in ['high','low']:
                compare_summary([growth(i,j) for i,j in zip(months,months[12:])
                                 if (cpi[j]>=1.04*cpi[i])==(condition=='high')],r[condition])
            compare(min(growth(i,j) for i in months for j in months if i<=j),r['drawdown'])
            for year,value in r['calendar'].items():
                compare(growth(str(int(year)-1)+'-12',year+'-12'),value)
            for date,rate in r['cagr'].items():
                months_elapsed=len(months)-1-months.index(date)
                compare(100*(math.exp(math.log(1+growth(date,months[-1])/100)*12/months_elapsed)-1),rate)
            if asset!='USD':
                def diffs(get): return [math.log(get(j)/get(i)) for i,j in zip(months,months[1:])]
                compare(st.correlation(diffs(price),diffs(cpi.get)),r['corr'])
    return checks
if __name__=='__main__':print(verify(),'comparisons passed')
