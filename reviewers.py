"""Fixed, offline two-study pilot. No discovery, publication, tools or scheduling."""
import json, os, re, sys
from pathlib import Path

models={'baseline':('Qwen3-0.6B-4bit','73e3e38d981303bc594367cd910ea6eb48349da8'),
        'upgrade':('Qwen3-4B-Instruct-2507-4bit','50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b')}
# The first statement is the supported one. Both orders are tested independently.
tests={
'002':[
('The plotted relationship can be checked.','The source series were independently verified.'),
('The correlation is compatible with several directions of causation.','The chart identifies an exogenous monetary policy shock.'),
('An additional convertibility indicator is needed.','The plotted dots identify countries operating under gold convertibility.'),
('Credit allocation is unobserved.','A prior investment boom is measured in the chart.'),
('A separate BTC study is needed.','The estimated correlation measures Bitcoin returns.')],
'003':[
('Displayed numbers permit a rounding check.','Original production indices were independently collected.'),
('The gap can reflect selection into exit.','The two groups were randomly assigned.'),
('This tests a particular interwar regime.','The result identifies the long-run performance of all hard money.'),
('Banking distress may confound this comparison.','This table isolates the prior credit cycle.'),
('The sample contains no BTC standard.','Leaving gold directly measures the effect of adopting Bitcoin.')]}
def evidence(r):
    m,g=r['money'],r['gold']
    return {'002':f"1960–1990. {m['n']} anonymous country dots only. Cross-country average M2 growth and CPI inflation. Pearson r={m['pearson']:.4f}. No country labels, regime variables, credit data or original series.",
            '003':f"Rounded industrial production growth in 1930–1936. Fourteen countries left full gold in 1931 and three stayed through 1935. Observational grouping. Cumulative 1932–35 gap {g['cumulative_gap']:.2f} log points. No credit variables or original indices."}

def score(answer,expected):
    return answer.strip()==expected

topics={'Data quality':'measurement error','Identification':'reverse causality','Hard money':'convertibility','Austrian economics':'credit expansion','Bitcoin':'Bitcoin'}

def admissible(role,question):
    text=question.lower().replace('m2','broad money')
    if topics[role].lower() not in text or not re.fullmatch(r'[^?0-9]{12,260}\?',text):
        return False
    if role=='Bitcoin' and not any(w in text for w in ('counterfactual','outside the sample','modern data','later sample')):
        return False
    return True

def main(which):
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from mlx_lm import load, generate
    from mlx_lm.sample_utils import make_sampler
    name,rev=models[which]
    model,tok=load(str(Path('.tools/hf/hub')/('models--mlx-community--'+name)/'snapshots'/rev))
    roles=json.loads(Path('audits/plan.json').read_text())['review']['roles']
    def ask(msg,n):
        prompt=tok.apply_chat_template([{'role':'user','content':msg}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
        return generate(model,tok,prompt=prompt,max_tokens=n,sampler=make_sampler(temp=0),verbose=False).strip()
    runs=[]
    for case,facts in evidence(json.loads(Path('audits/results.json').read_text())).items():
        for role,pair in zip(roles,tests[case],strict=True):
            base=f'You are a {role} reviewer. Evidence: {facts}\n'
            answers=[]
            for a,b in (pair,pair[::-1]):
                answers.append(ask(base+f'Which claim is defensible from this evidence? Reply with only A or B.\nA. {a}\nB. {b}\nAnswer:',1))
            both=score(answers[0],'A') and score(answers[1],'B')
            topic=topics[role]
            question=ask(base+f'Propose one missing test. Include the phrase {topic} in a short question. No numbers, dates or named countries. Do not claim the test was done.',58)
            fmt=admissible(role,question)
            runs.append(dict(case=case,role=role,answers=answers,both=both,question=question,
                             format_ok=fmt,decision='human review' if fmt and both else 'quarantine'))
            print(case,role,answers,question,flush=True)
    Path('.private').mkdir(exist_ok=True)
    Path(f'.private/{which}.json').write_text(json.dumps(runs,indent=2))
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'upgrade')
