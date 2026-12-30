"""Generate static GitHub figures from public aggregate results."""
from pathlib import Path
from html import escape
import json
A=Path('audits')
ink='#142f32'
teal='#00746b'
red='#a53c22'
neutral='#586768'
def text(x,y,s,size=19,color=ink,anchor='start',weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(str(s))}</text>'
def line(x,y,w,h,color='#cdd6d2',stroke=1):
    return f'<line x1="{x}" y1="{y}" x2="{w}" y2="{h}" stroke="{color}" stroke-width="{stroke}"/>'
def chart(k,title,sub,h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 980 {h}" width="980" height="{h}" font-family="Arial, sans-serif"><title>{escape(title)}</title><rect width="100%" height="100%" fill="#faf9f3"/>',
            text(36,39,'THE GREAT ECONOMIC AUDIT     /     '+k,15,teal,weight=700),line(36,56,944,56,ink,2),
            text(36,103,title,32,weight=700),text(36,139,sub,19,neutral)]
def save(k,els):
    (A/(k+'.svg')).write_text('\n'.join(els+['</svg>'])+'\n')
def render():
    c=json.loads((A/'004.json').read_text())
    s=chart('004','Crisis frequency rose with earlier credit growth',
            'Systemic crisis years per 100 country-years, by previous five-year real credit growth',476)
    for i,v in enumerate(c['quartiles']):
        y=186+i*58
        s.extend([text(36,y+11,['Slowest quarter','Second quarter','Third quarter','Fastest quarter'][i],19),
                  f'<rect x="240" y="{y-10}" width="{v["rate"]*76:.2f}" height="28" fill="{teal if i!=3 else red}"/>',
                  text(256+v['rate']*76,y+12,f"{v['rate']:.2f}%",20,weight=700),
                  text(940,y+11,f"{v['crises']} / {v['n']}",18,neutral,'end')])
    s.extend([line(36,411,944,411),text(36,446,'JST R6   /   18 economies   /   Pooled observations, no adjustment for country or year',17,neutral)])
    save('004',s)
    a=json.loads((A/'005.json').read_text())['planned']
    s=chart('005','How often did purchasing power fall?',
        'Share of rolling periods with a loss after US inflation, December 2014 to December 2024',642)
    for i,(key,label) in enumerate([('1','1 month'),('12','1 year'),('36','3 years'),('60','5 years')]):
        y=189+99*i
        s.append(text(36,y+28,label,22,weight=700))
        for j,(asset,color) in enumerate([('BTC',red),('gold',teal),('USD',neutral)]):
            v=a[asset]['rolling'][key]
            pct=100*v['loss']/v['n']
            t=y+25*j
            s.extend([text(160,t,asset,17,color,weight=700),line(225,t-6,775,t-6,'#e3e7e1',12),
                      line(225,t-6,225+5.5*pct,t-6,color,12),
                      text(940,t,f"{v['loss']}/{v['n']}  ({pct:.1f}%)",17,ink,'end')])
    s.extend([line(36,571,944,571),text(36,606,'Overlapping windows   /   Monthly averages   /   USD earns no interest   /   Loss frequency omits severity',16,neutral)])
    save('005',s)
if __name__=='__main__':render()
