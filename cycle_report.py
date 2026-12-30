"""Render audit figures and detailed sensitivity tables from published ledgers."""
from pathlib import Path
from html import escape
import json
P=Path('audits')
blue='#2459a6'
teal='#007568'
red='#a83b24'
ink='#142e42'

class Figure:
    def __init__(self,k,title,subtitle):
        self.k=k
        self.parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="558" viewBox="0 0 1000 558">',
                    '<title>'+escape(title)+'</title>','<rect width="1000" height="558" fill="#f8f6f0"/>']
        self.text(36,39,'THE GREAT ECONOMIC AUDIT    /    '+k,16,teal,700)
        self.text(36,83,title,32,ink,700)
        self.text(36,118,subtitle,18)
    def text(self,x,y,s,size=17,color=ink,w=400,anchor='start'):
        self.parts.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{color}" font-weight="{w}" text-anchor="{anchor}">{escape(s)}</text>')
    def line(self,x,y,u,v,c,w):
        self.parts.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{c}" stroke-width="{w}"/>')
    def point(self,x,y,c):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{c}"/>')
    def save(self):
        (P/(self.k+'.svg')).write_text('\n'.join(self.parts+['</svg>'])+'\n')

def interval(r):
    if r is None:return 'Unavailable'
    a,b=r['ci']
    return f"{r['beta']:+.3f} [{a:+.3f}, {b:+.3f}]"

def figures(a,b):
    f=Figure('009','Rate levels and rate cuts tell different stories',
             'Estimated change per percentage point, with 95% country-clustered intervals')
    for x,s,c in [(280,'Lower rate level',blue),(550,'One-year rate cut',teal)]:
        f.point(x,156,c)
        f.text(x+16,162,s,18,c,700)
    def scale(v):return 550+v*150
    for i in range(-2,3):
        x=scale(i)
        f.line(x,186,x,454,ink if i==0 else '#d8d9d7',1)
        f.text(x,480,str(i),17,anchor='middle')
    for i,(key,label) in enumerate([('loans','Mortgages, years 1–3'),('boom','Prices, years 1–3'),
                                    ('later','Prices, years 4–6'),('bust','Crisis, years 4–6')]):
        y=215+68*i
        f.text(35,y+5,label,17,ink,700)
        for dy,group,c in [(-12,'main',blue),(12,'cut',teal)]:
            r=a[group]['rate'][key]
            lo,hi=r['ci']
            f.line(scale(lo),y+dy,scale(hi),y+dy,c,3)
            f.point(scale(r['beta']),y+dy,c)
            f.text(890,y+dy+6,f"{r['beta']:+.3f}",17,c,700)
    f.text(36,515,'Real mortgage and house price growth in log points per year. Crisis probability in percentage points.',16)
    f.text(36,540,'JST R6  /  Country and year effects  /  1,470 level windows and 1,443 cut windows',15,teal,700)
    f.save()
    f=Figure('010','Falling prices often coincided with rising output',
             'Share of five-year windows by direction of real GDP per person, 18 economies')
    for x,s,c in [(230,'Output grew',teal),(540,'Output contracted',red)]:
        f.point(x,165,c)
        f.text(x+15,171,s,18,c,700)
    for i,(key,label) in enumerate([('below','Falling CPI'),('other','Other windows')]):
        r=b['main'][key]
        y=240+118*i
        n=r['n']
        losses=r['contractions']
        mid=230+690*(1-losses/n)
        f.text(36,y,label,20,ink,700)
        f.text(36,y+26,f'{n} windows')
        f.line(230,y,mid,y,teal,42)
        f.line(mid,y,920,y,red,42)
        f.text(247,y+7,f'{n-losses} grew  /  {100*(1-losses/n):.1f}%',19,'white',700)
        f.text(920,y+49,f'{losses} contracted  /  {100*losses/n:.1f}%',18,red,700,'end')
    f.line(36,440,950,440,'#cbd5cf',1)
    f.text(36,478,'These are raw counts. Only three falling-price windows began after 1947.',20,ink,700)
    f.text(36,516,'JST R6  /  Five-year grid from 1870  /  Windows touching 1914–19 or 1939–47 excluded',16,teal,700)
    f.save()

def tables(a,b):
    lines=['# Full sensitivity tables for 009 and 010','','Each estimate gives the slope and its pointwise 95% country-clustered interval. See the [plan](cycle-plan.md) for definitions.','','## 009 · Rate predictor','','| Sample | Windows | Countries | Crisis windows | Mortgage growth | Initial price growth | Later price growth | Later crisis risk |','|---|---:|---:|---:|---:|---:|---:|---:|']
    names=['Level','No early crisis','Pre-1914','After 1947','Cut']
    def row(values):
        lines.append('| '+' | '.join(map(str,values))+' |')
    for k,name in zip(['main','quiet','early','modern','cut'],names):
        r=a[k]
        row([name,r['n'],len(r['countries']),r['events'],*map(interval,r['rate'].values())])
    lines+=['','## 009 · Mortgage growth predictor','','Each slope corresponds to one extra annual log point of mortgage growth. The last row restricts the sample to rate-cut data availability.','','| Sample | Later price growth | Later crisis risk |','|---|---:|---:|']
    for k,name in zip(['main','quiet','early','modern','cut'],names):
        row([name,*map(interval,a[k]['lending'].values())])
    lines+=['','## 010 · Deflation indicator','','Counts are contractions / total. Means are annual log growth points. The deep row compares inflation below −1 annual log point with all other observations. The postwar comparison has only three exposed windows and is especially fragile. Crisis subgroups are descriptive.','','| Sample | Falling | Other | Falling mean | Other mean | Adjusted growth gap | Adjusted risk gap (pp) |','|---|---:|---:|---:|---:|---:|---:|']
    for k,r in b.items():
        if k=='US':continue
        g,h=r['below'],r['other']
        row([k,*[f"{x['contractions']}/{x['n']}" for x in (g,h)],*[f"{x['growth']:.2f}" for x in (g,h)],interval(r['output']),interval(r['risk'])])
    lines+=['','Outside excludes intervals touching 1929–39. Early ends before 1914. Modern begins after 1947. Wars restores the two excluded spans. Calm has no crisis flag in years 1–5. Shift changes the first starting year by the stated number of years.','','[009](009.md) · [010](010.md) · [Data credit and noncommercial share-alike terms](004.md)']
    (P/'cycle-tables.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':
    a,b=[json.loads((P/(k+'.json')).read_text()) for k in ['009','010']]
    figures(a,b)
    tables(a,b)
