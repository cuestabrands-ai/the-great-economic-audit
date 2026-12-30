"""Report externally scored decisions separately from role-level local fixtures."""
import json
from referee import R,engines,evaluate,layout,labels
from cycle_review import roles,challenges

def read(name):
    return json.loads((R/(name+'.json')).read_text())

def pct(x):
    return 'undefined' if x is None else f'{x:.1%}'

def bounds(interval):
    return 'undefined' if interval is None else ' to '.join(map(pct,interval))

def decision(r):
    ballots=[read('local-'+name) for name in engines]
    local={k:{role:all(b[k][role]==['A','B'] for b in ballots) for role in roles}
           for k in challenges()}
    a=r['all']
    return dict(screen=r['meets_screen'],coverage=a['coverage']>=.70,
                accepted_accuracy=(a['accuracy'] or 0)>=.90,
                class_floor=all(r[k]['correct_share']>=.75 for k in labels),
                local=local,independent_human_review='pending',autonomous_publication=False)

def reasons():
    ballots={k:read(k) for k in engines}
    reasons={'Invalid token':0,'Explicit uncertainty':0,'Order disagreement':0,'Model disagreement':0,'Accepted':0}
    for uid in ballots['4B']:
        answers=[[layout(uid,i)['ABCD'.index(c)] if c!='?' else '?' for i,c in enumerate(v[uid])]
                 for v in ballots.values()]
        if any('?' in p for p in answers): reason='Invalid token'
        elif any('unknown' in p for p in answers):reason='Explicit uncertainty'
        elif any(x!=y for x,y in answers):reason='Order disagreement'
        elif answers[0]!=answers[1]:reason='Model disagreement'
        else:reason='Accepted'
        reasons[reason]+=1
    return reasons

def render(r,d):
    a=r['all']
    t=reasons()
    if t['Accepted']!=a['accepted'] or sum(t.values())!=216:raise ValueError('Decision mismatch')
    passed=sum(sum(v.values()) for v in d['local'].values())
    lines=['# Reviewer validation · Audits 009 and 010','',
           '**Supervised research only.** Independent human adjudication is pending. Autonomous publication remains disabled.','',
           f"Both models agreed across both answer orders on **{a['accepted']} of 216** new papers. Of those decisions, **{a['hits']} matched** the external label and **{a['accepted']-a['hits']} differed**. The other {216-a['accepted']} papers were held. We ran 864 external predictions and 40 separate local choices.",'',
           '| Test | Result | Required | Pass |','|---|---:|---:|---|',
           f"| Coverage | {pct(a['coverage'])} | 70% | {d['coverage']} |",
           f"| Accuracy on accepted papers | {pct(a['accuracy'])} | 90% | {d['accepted_accuracy']} |",
           f"| Lowest correct share across classes | {pct(min(r[k]['correct_share'] for k in labels))} | 75% | {d['class_floor']} |",'',
           f"Approximate 95% Wilson intervals are {bounds(a['coverage_ci'])} for coverage and {bounds(a['accuracy_ci'])} for accepted accuracy. These describe paper-level counts in this selected sample. They do not account for label error, stratification or shared training data.",'',
           '## Which answers were difficult?','',
           '| Group | Papers | Accepted | Matched | Accuracy among accepted | Matched / all |',
           '|---|---:|---:|---:|---:|---:|']
    for k,name in [('all','Overall'),('econ','Economics'),('finance','Finance'),('+','Positive'),('-','Negative'),('None','Statistically null')]:
        x=r[k]
        lines.append(f"| {name} | {x['n']} | {x['accepted']} | {x['hits']} | {pct(x['accuracy'])} | {pct(x['correct_share'])} |")
    lines+=['',f"Weighting the three classes equally gives {pct(r['macro_correct_share'])} correct across all papers, counting holds as misses. Only 24 null cases were sampled. The [previous trial](../evidence.md) used equal class counts. A shift in overall accuracy cannot isolate the effect of this upgrade.",'',
            '## Why the reviewers held papers','',
            'Each paper enters the first applicable row, so a hold has one recorded reason even when more than one problem occurred.','',
            '| Outcome | Papers |','|---|---:|',*[f'| {k} | {v} |' for k,v in t.items()],'',
            '## What changed','',
            'The retrieval rule rewards passages that mention both the treatment and the outcome, and looks for explicit null language. It selects up to two excerpts. Option positions vary by paper and rotate on the second pass. Two pinned Qwen variants each give two greedy one-token replies. A hold follows any missing answer, uncertainty or disagreement. Neither model sees the answer key. These related models can share errors.','',
            'We excluded the previous 288 paper IDs before selecting 108 economics and 108 finance papers. The four rounds now cover 504 paper IDs. They are separate tests, with different protocols, on one external benchmark. Related papers or prior model exposure may remain. A null finding requires explicit evidence and differs from a missing result.','',
            '## Checks specific to 009 and 010','',
            f"Both reviewers selected the supported interpretation in both positions for **{passed}/10** locally written checks. The prompts use short evidence summaries and include a rotating uncertainty option. These diagnostics test interpretation of supplied facts. They cannot independently certify a paper or its calculations.",'',
            '| Role | 009 | 010 |','|---|---|---|']
    for role in roles:
        lines.append('| '+role+' | '+' | '.join('Agree' if d['local'][k][role] else 'Hold' for k in ['009','010'])+' |')
    lines+=['','## Sources and reproduction','',
            'Reference labels come from the machine-assisted [EconCausal benchmark](https://github.com/econaikaist/econcausal-benchmark/tree/4cb97b20f693966f127ead3dd55846c461cfaed1), EconCausal Authors, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). We sampled and reordered Task 1, retrieving linked abstract excerpts instead of supplying the original context. Abstracts can omit findings or describe an earlier paper version. Raw abstracts and answer keys are excluded. This evaluates retrieval and direction classification together. No external human referee assessed the new audits.','',
            'After [input setup](../../README.md), run `sh run-cycle-review.sh` on Apple Silicon. With the pinned external checkout and saved predictions, `python3 cycle_validation.py` reconstructs the scores, decisions and report without inference.','',
            '[Protocol](protocol.md) · [Scorer](../../referee.py) · [Raw 4B](4B.json) · [Raw 7B](7B.json) · [Scores](results.json) · [Local tests](../../cycle_review.py) · [Local 4B](local-4B.json) · [Local 7B](local-7B.json) · [Decision](decision.json)']
    return '\n'.join(lines)+'\n'

if __name__=='__main__':
    r=evaluate()
    d=decision(r)
    for name,obj in [('results',r),('decision',d)]:
        (R/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
    (R/'README.md').write_text(render(r,d))
