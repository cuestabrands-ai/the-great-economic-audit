"""Offline, same-model reviewers. Only derived public facts are passed to the model."""
import os, json
from pathlib import Path
os.environ['HF_HUB_OFFLINE']='1'
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler

revision='73e3e38d981303bc594367cd910ea6eb48349da8'
model_dir=Path('.tools/hf/hub/models--mlx-community--Qwen3-0.6B-4bit/snapshots')/revision
roles={
    'Data quality':'Which included or excluded country-years should be checked against a historical source?',
    'Identification':'How could slow growth itself raise the ratio? Ask about reverse causality.',
    'Hard money':'What evidence of gold convertibility versus fiat would a hard-money hypothesis require?',
    'Austrian economics':'How would you test whether a private credit boom preceded the downturn?',
    'Bitcoin':'What separate evidence could test a Bitcoin monetary regime outside this historical sample?',
}
def main():
    r=json.loads(Path('results.json').read_text())
    if not r['verified'] or not set(r['p']['lenses']).issubset(roles):
        raise ValueError('Review inputs incomplete')
    model,tok=load(str(model_dir))
    drafts=[]
    for key,paper in [('1111','Reinhart and Rogoff (2010)'),('0000','Herndon, Ash and Pollin (2014)')]:
        cell=r['cells'][key]
        facts=(f"{paper}, 1946–2009. Above 90% central government debt/GDP, mean annual real GDP growth "
               f"was {cell['computed']:.2f}% across {cell['countries']} countries and {cell['years']} country-years. "
               + ('Countries weighted equally. New Zealand contributes only 1951.' if key=='1111' else
                  'Each country-year weighted equally. Belgium contributes 25 years.')
               + ' This is descriptive. The panel measures debt and growth, without monetary regime indicators.')
        for role,task in roles.items():
            messages=[{'role':'system','content':'You are an economics referee. Write one short, falsifiable research question in English. No answer, no invented findings.'},
                      {'role':'user','content':facts+'\nYour role is '+role+'. '+task}]
            prompt=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
            answer=generate(model,tok,prompt=prompt,sampler=make_sampler(temp=0),max_tokens=85,verbose=False).strip()
            drafts.append(dict(paper=paper,role=role,messages=messages,question=answer,status='unreviewed'))
            print(role,answer[:150],flush=True)
    Path('.private').mkdir(exist_ok=True)
    Path('.private/reviews.json').write_text(json.dumps(dict(revision=revision,drafts=drafts),indent=2))
if __name__=='__main__':
    main()
