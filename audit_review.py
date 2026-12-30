"""Two-paper diagnostic with authored distractors. Never part of the external benchmark."""
from pathlib import Path
import json,os,sys
from benchmark import engines

roles=['Data quality','Identification','Hard money','Austrian economics','Bitcoin']
cases={
 '004':[
 ('The revised panel is a different sample.','The revised panel reproduces the original sample exactly.'),
 ('Crisis risk rose with past credit growth.','A policy change was identified as the source of higher crisis risk.'),
 ('A convertibility comparison requires more evidence.','The fitted credit model distinguishes convertibility from discretionary issuance.'),
 ('The subsequent investment change is compatible with zero.','The estimates establish a post-boom investment decline.'),
 ('Private credit under BTC settlement remains a separate question.','BTC settlement was one of the observed arrangements.')],
 '005':[
 ('Early missing quotes may affect the initial monthly mean.','All opening-month prices were observed.'),
 ('A realized-inflation comparison leaves the surprise response open.','The rolling windows directly test announcement surprises.'),
 ('The comparison concerns gold as an asset.','The gold return identifies the effect of adopting gold convertibility.'),
 ('The return series cannot isolate a bank credit mechanism.','The price series identify the effect of commercial bank lending.'),
 ('BTC had fewer one-year losses but a worse extreme loss than gold.','BTC had fewer one-year losses and a milder extreme loss than gold.')]}
def evidence():
    c=json.loads(Path('audits/004.json').read_text())
    a=json.loads(Path('audits/005.json').read_text())['planned']
    def perf(k):
        p=a[k]['rolling']['12']
        return f"{k} lost in {p['loss']} windows. Worst return {p['worst']:.2f}%."
    return {'004':f"1870–2008, updated 18-country panel versus original 14. Observational fixed effects. Prior real loan growth crisis slope {c['main']['beta']:.3f}. Subsequent investment share change slope 95% interval {c['unwind']['ci'][0]:.3f} to {c['unwind']['ci'][1]:.3f}. No monetary regime indicator.",
            '005':'2014–2024, rolling real one-year returns from prices and realized CPI only. Opening BTC month has missing quotes. '+perf('BTC')+' '+perf('gold')}
def run(tag):
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from mlx_lm import load,batch_generate
    from mlx_lm.sample_utils import make_sampler
    name,rev=engines[tag]
    model,tok=load(str(Path('.tools/hf/hub')/('models--mlx-community--'+name)/'snapshots'/rev))
    out={}
    for study,facts in evidence().items():
        out[study]={}
        for role,pair in zip(roles,cases[study],strict=True):
            batch=[]
            for a,b in [pair,pair[::-1]]:
                msg=f'Act as a {role} reviewer. Which statement is justified by these facts? {facts}\nA. {a}\nB. {b}\nAnswer only A or B.'
                batch.append(tok.apply_chat_template([dict(role='user',content=msg)],tokenize=True,add_generation_prompt=True,enable_thinking=False))
            answers=batch_generate(model,tok,batch,max_tokens=1,sampler=make_sampler(temp=0)).texts
            out[study][role]=[x.strip() if x.strip() in ['A','B'] else '?' for x in answers]
            print(tag,study,role,out[study][role],flush=True)
    Path('validation/case-'+tag+'.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
