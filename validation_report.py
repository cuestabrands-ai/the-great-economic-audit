"""Build the public model scorecard from the frozen predictions and local reference set."""
from pathlib import Path
import json
from score_external import evaluate, engines
from release_check import gate
from audit_review import roles,cases

def percent(x):
    return f'{x:.1%}' if x is not None else 'undefined'

def render():
    m=evaluate()
    d=gate()
    all_results=m['all']
    status='External screen passed' if m['meets_screen'] else 'External screen failed'
    out=['# Independent test set · reviewer validation', '',
         f'**{status}. Autonomous release is blocked.** '
         f'The two reviewers agreed in both answer orders on {all_results["accepted"]} of 96 distinct papers. '
         f'{all_results["hits"]} of those decisions matched the external labels. '
         'No independent human audit has been completed.', '',
         '## How often did both reviewers reach a usable answer?', '',
         '| Subset | Papers | Unanimous | Correct unanimous | Coverage | Accuracy when unanimous | Correct share of all |',
         '|---|---:|---:|---:|---:|---:|---:|']
    for k,title in [('all','All'),('econ','Economics'),('finance','Finance'),('+','Positive'),('-','Negative'),('None','No significant effect')]:
        v=m[k]
        out.append(f'| {title} | {v["n"]} | {v["accepted"]} | {v["hits"]} | {percent(v["coverage"])} | {percent(v["accuracy"])} | {percent(v["correct_share"])} |')
    out+=['','Approximate 95% Wilson intervals across papers follow.']
    for field,title in [('coverage_ci','Coverage'),('accuracy_ci','Accuracy among unanimous decisions')]:
        ci=all_results[field]
        if ci:out += [f'- {title} ranged from {percent(ci[0])} to {percent(ci[1])}.']
    out+=['','## Frozen decision thresholds','',
          '| Requirement | Observed | Result |','|---|---:|---|']
    for name,threshold,value in [('Coverage ≥ 70%',.7,all_results['coverage']),
                                 ('Accuracy among unanimous decisions ≥ 90%',.9,all_results['accuracy']),
                                 ('Correct unanimous share ≥ 75% in every class',.75,min(m[k]['correct_share'] for k in ('+','-','None')))]:
        out.append(f'| {name} | {percent(value)} | {"Pass" if value is not None and value>=threshold else "Fail"} |')
    out+=['','## Model diagnostics','',
          'Each reviewer answered the same 96 items in two option orders. The 192 choices per model are dependent. The order checks count papers.','','| Model | Correct choices / 192 | Same valid prediction / 96 | Both orders correct / 96 | Both correct on null findings / 32 |',
          '|---|---:|---:|---:|---:|']
    for tag,v in all_results['models'].items():
        out.append(f'| {engines[tag][0]} | {v["correct_choices"]} | {v["same"]} | {v["both_right"]} | {m["None"]["models"][tag]["both_right"]} |')
    comparison='less accurate than' if all_results['models']['7B']['correct_choices'] < all_results['models']['4B']['correct_choices'] else 'at least as accurate as'
    null=m['None']
    out+=['',f"The 7B challenger was {comparison} the 4B reviewer on this task. Of the {null['accepted']} null cases with unanimous decisions, {null['accepted']-null['hits']} were incorrectly assigned a direction. The models differ in instruction tuning and generation, so the result does not isolate model size. Keep the 7B model as a diagnostic challenger only.",'', '## Checks specific to 004 and 005','',
          'These ten locally authored contrasts test whether the models reject an unsupported interpretation of a short evidence summary. Each cell records agreement with the intended answer across both models and both orders. A hold requires human review. These checks carry no weight in the external score.','',
          '| Role | 004 | 005 |','|---|---|---|']
    for role in roles:
        out.append('| '+role+' | '+' | '.join('Hold' if [k,role] in d['case_roles_for_review'] else 'Agree' for k in cases)+' |')
    out+=['','[4B case choices](case-4B.json) · [7B case choices](case-7B.json) · [Case prompts](../audit_review.py)','',
          '## What the test means','',
          'The most consequential failure is coverage of null results. Requiring unanimity can filter disagreements while still accepting the same mistaken inference twice. Do not treat agreement as evidence that an article is correct. Keep automatic screening off. The next evaluation should give reviewers actual estimates, uncertainty intervals and source locations, with independent human labels and fresh papers that were never used for prompt design.','',
          'EconCausal supplies externally curated direction labels. Predicting a finding from context does not test whether an agent can detect an error in a full paper. The two-study results in this repository rely on calculations and editorial interpretation, not reviewer votes.','',
          '[External benchmark and limitations](methods.md) · [Frozen protocol](protocol.md) · [Scores](results.json) · [Release decision](decision.json)']
    return '\n'.join(out)+'\n'
if __name__=='__main__':Path('validation/README.md').write_text(render())
