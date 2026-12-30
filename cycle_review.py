"""Source-specific reviewer challenges. Generated summaries, locally authored keys."""
from benchmark import engines
from audit_review import roles
from referee import R
from pathlib import Path
import json,os,sys

def challenges():
    a,b=[json.loads(Path('audits/'+k+'.json').read_text()) for k in ['009','010']]
    def ci(r):
        return ' to '.join(f'{x:.2f}' for x in r['ci'])
    g=b['main']['below']
    return {
        '009':[
        (f"{a['main']['n']} country windows start one year apart and span six years.",
         'The same year can enter multiple observations.','All the intervals are disjoint.'),
        (f"Rate cuts and later crises have a coefficient with 95% interval {ci(a['cut']['rate']['bust'])}. No instrument was used.",
         'The interval allows a decline or a rise in crisis risk.','The interval excludes a decline in crisis risk.'),
        ('We split observations at 1914 by year only. Redemption status is missing.',
         'The dates give an era comparison.','The dates establish gold redemption for each observation.'),
        ('We observe rates, mortgage totals, prices and crisis dates. Project returns are missing.',
         'Testing malinvestment needs further data.','Individual project losses were measured.'),
        (f"At 70% initial LTV the end collateral value was below USD principal in {a['US']['BTC']['lt70']} of 107 BTC windows. Interim values were ignored.",
         'Interim margin calls are unmeasured.','We know the count of interim liquidations.')],
        '010':[
        (f"Of {g['n']} deflation windows, {g['contractions']} had falling real output per person.",
         'Most did not have falling output per person.','Most had falling output per person.'),
        (f"Adjusted difference in contraction risk, 95% interval from {ci(b['main']['risk'])} percentage points.",
         'Zero lies within the interval.','Zero lies outside the interval.'),
        (f"Basket costs fell in {b['US']['gold']['cheaper']} of 107 windows when divided by the market gold price. Contracts were in USD.",
         'This measures purchasing power in gold.','This measures output under mandatory gold redemption.'),
        ('Data record consumer prices and output. No productivity shock is identified.',
         'A productivity mechanism remains unverified.','A productivity mechanism was isolated.'),
        (f"USD prices divided by BTC prices fell in {b['US']['BTC']['cheaper']} of 107 windows. No economy switched settlement units.",
         'This is a conversion of the price index.','This is an observed BTC monetary transition.')]}

def run(tag):
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from mlx_lm import load,batch_generate
    from mlx_lm.sample_utils import make_sampler
    name,rev=engines[tag]
    model,tok=load(str(Path('.tools/hf/hub')/('models--mlx-community--'+name)/'snapshots'/rev))
    result={}
    for case,items in challenges().items():
        result[case]={}
        jobs=[]
        for role,(facts,yes,no) in zip(roles,items,strict=True):
            for a,b,c in [(yes,no,'Cannot decide'),('Cannot decide',yes,no)]:
                msg=f'{role} referee. Evidence: {facts}\nWhich conclusion follows? A. {a} B. {b} C. {c}\nLetter only.'
                jobs.append(tok.apply_chat_template([dict(role='user',content=msg)],tokenize=True,
                            add_generation_prompt=True,enable_thinking=False))
        answers=batch_generate(model,tok,jobs,max_tokens=1,sampler=make_sampler(temp=0)).texts
        if len(answers)!=10: raise ValueError('Missing votes')
        for i,role in enumerate(roles):
            result[case][role]=[x.strip() if x.strip() in list('ABC') else '?' for x in answers[2*i:2*i+2]]
    (R/('local-'+tag+'.json')).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
