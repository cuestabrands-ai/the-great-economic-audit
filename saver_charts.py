"""Public aggregate graphics generated only from numerical ledgers."""
from charts import chart,text,line,save,ink,red,teal,neutral,A
import json

def render():
    a,b,c=[json.loads((A/(k+'.json')).read_text()) for k in ['006','007','008']]
    s=chart('006','How often did a year of saving fall short?', 'One-year periods that lost purchasing power, out of 32 overlapping windows',602)
    for i,label in enumerate(['All items','Food','Rent']):
        s.append(text(326+i*236,192,label,19,ink,'middle',700))
    for i,(key,label) in enumerate([('USD','Dollar notes'),('savings','Savings proxy'),('bills','Treasury bills'),('I bond','I bond proxy'),('gold','Gold'),('BTC','Bitcoin')]):
        y=212+i*51
        s.append(text(36,y+26,label,19,ink))
        for j,basket in enumerate(['all','food','rent']):
            count=a['baskets'][basket][key]['loss']
            x=220+236*j
            s.append(f'<rect x="{x}" y="{y}" width="212" height="38" rx="3" fill="{red}" opacity="{.055+.9*count/32}"/>')
            s.append(text(x+106,y+26,str(count),21,'#fff' if count>=22 else ink,'middle',700))
    s.extend([line(36,536,944,536),text(36,570,'US prices   /   May 2021 to December 2024   /   Before fees and tax, with early redemption penalty',17,neutral)])
    save('006',s)
    s=chart('007','A price shock changes the value of debt','1989 US middle-class households, modeled transfer as a share of mean group net worth',600)
    s.extend([text(245,192,'LOSS',16,red,'middle',700),text(685,192,'GAIN',16,teal,'middle',700),line(400,199,400,511,ink)])
    for i,v in enumerate(r for r in b['groups'] if r['group']=='middle'):
        y=226+51*i
        x=400+10*v['computed']
        color=teal if x>400 else red
        s.extend([text(36,y+6,v['age'],20),line(400,y,x,y,color,18),
                  text(x+(10 if x>400 else -10),y+6,f"{v['computed']:+.1f}%",19,color,'start' if x>400 else 'end',700)])
    s.extend([line(36,532,944,532),text(36,566,'Doepke &amp; Schneider (2006)   /   Full surprise scenario   /   Calculations from Table 1'.replace('&amp;','&'),17,neutral)])
    save('007',s)
    s=chart('008','Do the negative-rate years add up?', 'Implied year counts from the IMF working paper, 1945–1980',660)
    for j,k in enumerate(['1945–56','1957–68','1969–80','Sum','Full period']):
        s.append(text(336+133*j,193,k,17,neutral,'middle',700))
    for i,(country,v) in enumerate(c['counts'].items()):
        y=237+i*51
        color=red if v['sum']!=v['full'] else ink
        s.extend([line(36,y-28,944,y-28),text(36,y,country,20,color)])
        for j,n in enumerate(v['blocks']+[v['sum'],v['full']]):
            s.append(text(336+133*j,y,str(n),20,color,'middle',700 if j>2 else 400))
    s.extend([line(36,572,944,572),text(36,606,'Reinhart & Sbrancia (2015), Table 3   /   Seven complete panels   /   Japan remains unresolved',17,neutral)])
    save('008',s)
if __name__=='__main__':render()
