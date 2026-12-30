"""Local reviewer unit tests, separate from independently sourced external labels."""
from benchmark import engines
from audit_review import roles
from pathlib import Path
import json,os,sys
from evidence_review import R

checks={
'006':[
('These are overlapping US windows.','Every observation is an independent year.'),
('Costs may affect the comparison.','The exercise identifies the causal effect of Fed policy.'),
('The gold results concern a traded asset.','The analysis tested gold convertibility.'),
('The exercise cannot identify a credit boom.','Asset returns alone identify malinvestment.'),
('BTC had a deeper worst loss than gold.','BTC had a milder worst loss than gold.')],
'007':[
('The results describe group averages.','The results describe every household in each group.'),
('Existing nominal contracts explain the simulated repricing.','The simulation identifies the first recipients of new money.'),
('Unexpected deflation can raise real debt burdens.','Unexpected deflation always benefits debtors.'),
('Testing injection order needs additional evidence.','The balance-sheet calculation measures injection order.'),
('Bitcoin is outside this historical sample.','The study observes households using BTC in 1989.')],
'008':[
('The Japan counts need reconciliation.','The Japan totals agree within rounding.'),
('Negative real returns have multiple possible explanations.','The arithmetic proves deliberate coercion.'),
('Contractual rates differ from market total returns.','A contractual rate is always a total return.'),
('Investment quality is unobserved.','Negative returns establish capital misallocation.'),
('There is no observed BTC comparison.','The sample identifies tax rates under a Bitcoin standard.')]}
def evidence():
    a,b,c=[json.loads(Path('audits/'+k+'.json').read_text()) for k in checks]
    real=a['baskets']['all']
    jp=c['counts']['Japan']
    return {
      '006':f"32 overlapping US annual windows. Gross traded BTC worst real return {real['BTC']['worst']:.2f}%, gold {real['gold']['worst']:.2f}%. Only asset prices, rates and baskets.",
      '007':f"1989 US mean household net nominal positions by group repriced for a hypothetical surprise. {b['matched']} full surprise group values matched. No transaction flows. Debts are fixed in nominal terms.",
      '008':f"1945–1980 historical negative real contractual rates. Japan implied years: full {jp['full']}, parts {jp['blocks']}. Market returns also include price changes. No direct policy intent data."}
def run(tag):
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from mlx_lm import load,batch_generate
    from mlx_lm.sample_utils import make_sampler
    name,rev=engines[tag]
    model,tok=load(str(Path('.tools/hf/hub')/('models--mlx-community--'+name)/'snapshots'/rev))
    result={}
    for case,facts in evidence().items():
        result[case]={}
        for role,pair in zip(roles,checks[case],strict=True):
            batch=[]
            for a,b in [pair,pair[::-1]]:
                msg=f'{role} review. Evidence: {facts}\nWhich interpretation is supported? A: {a} B: {b} D: insufficient evidence. One letter only.'
                batch.append(tok.apply_chat_template([dict(role='user',content=msg)],tokenize=True,add_generation_prompt=True,enable_thinking=False))
            answers=batch_generate(model,tok,batch,max_tokens=1,sampler=make_sampler(temp=0)).texts
            result[case][role]=[x.strip() if x.strip() in ['A','B','D'] else '?' for x in answers]
        print(tag,case,flush=True)
    (R/('local-'+tag+'.json')).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
