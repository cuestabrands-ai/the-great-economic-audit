"""Rescore private model outputs without exporting their text."""
from pathlib import Path
from reviewers import models, admissible, score, tests
import json

def evaluate(name):
    runs=json.loads(Path(f'.private/{name}.json').read_text())
    roles=json.loads(Path('audits/plan.json').read_text())['review']['roles']
    if [(r['case'],r['role']) for r in runs]!=[(c,k) for c in tests for k in roles]:
        raise ValueError('Unexpected or incomplete run')
    out=[]
    for r in runs:
        correct=sum(score(a,b) for a,b in zip(r['answers'],'AB',strict=True))
        out.append(dict(case=r['case'],role=r['role'],answers=r['answers'],correct=correct,
                        eligible=correct==2 and admissible(r['role'],r['question'])))
    return dict(model=models[name][0],correct=sum(x['correct'] for x in out),
                both=sum(x['correct']==2 for x in out),eligible=sum(x['eligible'] for x in out),items=out)

if __name__=='__main__':
    results={name:evaluate(name) for name in models}
    Path('audits/review-scores.json').write_text(json.dumps(results,indent=2)+'\n')
    for x in results.values():
        print(x['model'],x['correct'],x['both'],x['eligible'])
