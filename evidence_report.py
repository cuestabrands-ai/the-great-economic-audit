"""Summarize v2 and v3 with explicit abstention and a hard stop on external release."""
import json
from pathlib import Path
import evidence_review as v2
import rotating as v3
from saver_review import roles,checks
from benchmark import engines

def pct(x):
    return 'undefined' if x is None else f'{x:.1%}'

def gate():
    results=[v2.evaluate(),v3.evaluate()]
    ballots={tag:json.loads((v2.R/f'local-{tag}.json').read_text()) for tag in engines}
    holds=[[case,r] for case in checks for r in roles if not all(b[case][r]==['A','B'] for b in ballots.values())]
    return dict(passed_screens=[x['meets_screen'] for x in results],hold=holds,human_review='pending',
                autonomous_publication=False,automatic_discovery=False)

def render():
    decision=gate()
    out=['# Evidence-based review trial · Audits 006–008','',
         '**Decision: retain supervised review. No autonomous release.** The two new tests cover 192 distinct paper IDs and 768 predictions. Neither sample reuses a paper from the first 96-case run. The reference labels were produced externally using a machine-assisted pipeline. No independent human adjudication has occurred.','',
         'The reviewers now receive evidence from a linked working paper abstract. They can distinguish a stated null result from insufficient evidence. A decision counts only if both models select the same substantive label in both answer orders. An uncertain or invalid choice blocks the decision. See the [original scoring criteria](protocol.md).','',
         '## What happened','',
         '| Run | Accepted / 96 | Matched labels | Coverage | Accuracy if accepted | Correct null cases / 32 |',
         '|---|---:|---:|---:|---:|---:|']
    for folder,label in [('','Original context only'),('v2','One excerpt'),('v3','Two excerpts, rotated abstention')]:
        m=json.loads((Path('validation')/folder/'results.json').read_text())
        a=m['all']
        out.append(f"| {label} | {a['accepted']} | {a['hits']} | {pct(a['coverage'])} | {pct(a['accuracy'])} | {m['None']['hits']} |")
    out+=['','The first new test returned no unanimous decision. The 7B model chose D on 157 of 192 prompts. D always meant insufficient evidence. We kept these results and committed the next design before running on a disjoint cohort. In the follow-up the abstention option moved from D to B and the retrieval rule selected up to two sentences. Because sample, wording and inputs changed, the differences cannot be attributed solely to the upgrade.','',
          '## Diagnostics','',
          '| Round | Model | Explicit abstentions / 192 | Correct choices / 192 | Correct both ways / 96 |',
          '|---|---|---:|---:|---:|']
    for trial in [v2,v3]:
        m=trial.evaluate()
        for tag,x in m['all']['models'].items():
            out.append(f"| {trial.R.name} | {tag} | {m['explicit_abstentions'][tag]} | {x['correct_choices']} | {x['both_right']} |")
    m=v3.evaluate()
    out+=['','## Final disjoint sample','','| Group | Papers | Accepted | Correct | Correct share of all |',
          '|---|---:|---:|---:|---:|']
    for key,name in [('econ','Economics'),('finance','Finance'),('+','Positive'),('-','Negative'),('None','Statistically null')]:
        a=m[key]
        out.append(f"| {name} | {a['n']} | {a['accepted']} | {a['hits']} | {pct(a['correct_share'])} |")
    out+=['','The minimum requirements were 70% coverage, 90% accuracy among accepted papers and 75% correct unanimous decisions per class. Conditional accuracy is undefined if there are no decisions. The unit of evaluation is a paper. Multiple answers on one paper are dependent. Both models are Qwen variants with potentially related errors.','',
          '## Checks against the three audit summaries','',
          'These 15 contrasts are separate, locally written tests. Agree requires the supported answer in both positions from both models. Hold includes abstentions and disagreements. A hold is not an allegation about a paper.','',
          '| Role | 006 | 007 | 008 |','|---|---|---|---|']
    for role in roles:
        out.append('| '+role+' | '+' | '.join('Hold' if [k,role] in decision['hold'] else 'Agree' for k in checks)+' |')
    out+=['','[Case questions](../saver_review.py) · [4B answers](v2/local-4B.json) · [7B answers](v2/local-7B.json) · [Decision](v3/decision.json)','',
          '## Limits and reproduction','',
          'We used [EconCausal](https://github.com/econaikaist/econcausal-benchmark/tree/4cb97b20f693966f127ead3dd55846c461cfaed1), EconCausal Authors, CC BY-NC 4.0, for noncommercial research. We sampled and reordered the Task 1 labels and replaced context with abstract passages retrieved by term overlap. Linked working papers may differ from final articles. The selected sentences can omit important findings. Neither abstracts nor answer keys are redistributed. The results evaluate retrieval and classification together. They do not certify numerical calculations, causal conclusions or detection of misconduct.','',
          'Run `sh run-evidence-review.sh` locally on Apple Silicon for the full trial. With the [pinned checkout](methods.md) in place, `python3 evidence_report.py` rescores saved predictions without model downloads. Files use opaque hashes, not personal data. All author-facing actions and publication remain manual.','',
          '[First protocol](v2/protocol.md) · [v2 code](../evidence_review.py) · [v2 scores and intervals](v2/results.json) · [Follow-up protocol](v3/protocol.md) · [v3 code](../rotating.py) · [v3 scores and intervals](v3/results.json)']
    return '\n'.join(out)+'\n'
if __name__=='__main__':
    (v3.R/'decision.json').write_text(json.dumps(gate(),indent=2)+'\n')
    Path('validation/evidence.md').write_text(render())
