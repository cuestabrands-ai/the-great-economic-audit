# Evidence-based review trial · Audits 006–008

**Decision: retain supervised review. No autonomous release.** The two new tests cover 192 distinct paper IDs and 768 predictions. Neither sample reuses a paper from the first 96-case run. The reference labels were produced externally using a machine-assisted pipeline. No independent human adjudication has occurred.

The reviewers now receive evidence from a linked working paper abstract. They can distinguish a stated null result from insufficient evidence. A decision counts only if both models select the same substantive label in both answer orders. An uncertain or invalid choice blocks the decision. See the [original scoring criteria](protocol.md).

## What happened

| Run | Accepted / 96 | Matched labels | Coverage | Accuracy if accepted | Correct null cases / 32 |
|---|---:|---:|---:|---:|---:|
| Original context only | 39 | 21 | 40.6% | 53.8% | 1 |
| One excerpt | 0 | 0 | 0.0% | undefined | 0 |
| Two excerpts, rotated abstention | 50 | 42 | 52.1% | 84.0% | 10 |

The first new test returned no unanimous decision. The 7B model chose D on 157 of 192 prompts. D always meant insufficient evidence. We kept these results and committed the next design before running on a disjoint cohort. In the follow-up the abstention option moved from D to B and the retrieval rule selected up to two sentences. Because sample, wording and inputs changed, the differences cannot be attributed solely to the upgrade.

## Diagnostics

| Round | Model | Explicit abstentions / 192 | Correct choices / 192 | Correct both ways / 96 |
|---|---|---:|---:|---:|
| v2 | 4B | 127 | 45 | 13 |
| v2 | 7B | 157 | 20 | 0 |
| v3 | 4B | 48 | 113 | 50 |
| v3 | 7B | 41 | 106 | 44 |

## Final disjoint sample

| Group | Papers | Accepted | Correct | Correct share of all |
|---|---:|---:|---:|---:|
| Economics | 48 | 26 | 21 | 43.8% |
| Finance | 48 | 24 | 21 | 43.8% |
| Positive | 32 | 16 | 15 | 46.9% |
| Negative | 32 | 17 | 17 | 53.1% |
| Statistically null | 32 | 17 | 10 | 31.2% |

The minimum requirements were 70% coverage, 90% accuracy among accepted papers and 75% correct unanimous decisions per class. Conditional accuracy is undefined if there are no decisions. The unit of evaluation is a paper. Multiple answers on one paper are dependent. Both models are Qwen variants with potentially related errors.

## Checks against the three audit summaries

These 15 contrasts are separate, locally written tests. Agree requires the supported answer in both positions from both models. Hold includes abstentions and disagreements. A hold is not an allegation about a paper.

| Role | 006 | 007 | 008 |
|---|---|---|---|
| Data quality | Hold | Hold | Hold |
| Identification | Hold | Hold | Hold |
| Hard money | Hold | Hold | Hold |
| Austrian economics | Hold | Hold | Hold |
| Bitcoin | Agree | Hold | Hold |

[Case questions](../saver_review.py) · [4B answers](v2/local-4B.json) · [7B answers](v2/local-7B.json) · [Decision](v3/decision.json)

## Limits and reproduction

We used [EconCausal](https://github.com/econaikaist/econcausal-benchmark/tree/4cb97b20f693966f127ead3dd55846c461cfaed1), EconCausal Authors, CC BY-NC 4.0, for noncommercial research. We sampled and reordered the Task 1 labels and replaced context with abstract passages retrieved by term overlap. Linked working papers may differ from final articles. The selected sentences can omit important findings. Neither abstracts nor answer keys are redistributed. The results evaluate retrieval and classification together. They do not certify numerical calculations, causal conclusions or detection of misconduct.

Run `sh run-evidence-review.sh` locally on Apple Silicon for the full trial. With the [pinned checkout](methods.md) in place, `python3 evidence_report.py` rescores saved predictions without model downloads. Files use opaque hashes, not personal data. All author-facing actions and publication remain manual.

[First protocol](v2/protocol.md) · [v2 code](../evidence_review.py) · [v2 scores and intervals](v2/results.json) · [Follow-up protocol](v3/protocol.md) · [v3 code](../rotating.py) · [v3 scores and intervals](v3/results.json)
