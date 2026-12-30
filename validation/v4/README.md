# Reviewer validation · Audits 009 and 010

**Supervised research only.** Independent human adjudication is pending. Autonomous publication remains disabled.

Both models agreed across both answer orders on **54 of 216** new papers. Of those decisions, **52 matched** the external label and **2 differed**. The other 162 papers were held. We ran 864 external predictions and 40 separate local choices.

| Test | Result | Required | Pass |
|---|---:|---:|---|
| Coverage | 25.0% | 70% | False |
| Accuracy on accepted papers | 96.3% | 90% | True |
| Lowest correct share across classes | 8.3% | 75% | False |

Approximate 95% Wilson intervals are 19.7% to 31.2% for coverage and 87.5% to 99.0% for accepted accuracy. These describe paper-level counts in this selected sample. They do not account for label error, stratification or shared training data.

## Which answers were difficult?

| Group | Papers | Accepted | Matched | Accuracy among accepted | Matched / all |
|---|---:|---:|---:|---:|---:|
| Overall | 216 | 54 | 52 | 96.3% | 24.1% |
| Economics | 108 | 30 | 29 | 96.7% | 26.9% |
| Finance | 108 | 24 | 23 | 95.8% | 21.3% |
| Positive | 96 | 29 | 28 | 96.6% | 29.2% |
| Negative | 96 | 23 | 22 | 95.7% | 22.9% |
| Statistically null | 24 | 2 | 2 | 100.0% | 8.3% |

Weighting the three classes equally gives 20.1% correct across all papers, counting holds as misses. Only 24 null cases were sampled. The [previous trial](../evidence.md) used equal class counts. A shift in overall accuracy cannot isolate the effect of this upgrade.

## Why the reviewers held papers

Each paper enters the first applicable row, so a hold has one recorded reason even when more than one problem occurred.

| Outcome | Papers |
|---|---:|
| Invalid token | 1 |
| Explicit uncertainty | 151 |
| Order disagreement | 7 |
| Model disagreement | 3 |
| Accepted | 54 |

## What changed

The retrieval rule rewards passages that mention both the treatment and the outcome, and looks for explicit null language. It selects up to two excerpts. Option positions vary by paper and rotate on the second pass. Two pinned Qwen variants each give two greedy one-token replies. A hold follows any missing answer, uncertainty or disagreement. Neither model sees the answer key. These related models can share errors.

We excluded the previous 288 paper IDs before selecting 108 economics and 108 finance papers. The four rounds now cover 504 paper IDs. They are separate tests, with different protocols, on one external benchmark. Related papers or prior model exposure may remain. A null finding requires explicit evidence and differs from a missing result.

## Checks specific to 009 and 010

Both reviewers selected the supported interpretation in both positions for **5/10** locally written checks. The prompts use short evidence summaries and include a rotating uncertainty option. These diagnostics test interpretation of supplied facts. They cannot independently certify a paper or its calculations.

| Role | 009 | 010 |
|---|---|---|
| Data quality | Hold | Agree |
| Identification | Agree | Agree |
| Hard money | Hold | Hold |
| Austrian economics | Agree | Agree |
| Bitcoin | Hold | Hold |

## Sources and reproduction

Reference labels come from the machine-assisted [EconCausal benchmark](https://github.com/econaikaist/econcausal-benchmark/tree/4cb97b20f693966f127ead3dd55846c461cfaed1), EconCausal Authors, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). We sampled and reordered Task 1, retrieving linked abstract excerpts instead of supplying the original context. Abstracts can omit findings or describe an earlier paper version. Raw abstracts and answer keys are excluded. This evaluates retrieval and direction classification together. No external human referee assessed the new audits.

After [input setup](../../README.md), run `sh run-cycle-review.sh` on Apple Silicon. With the pinned external checkout and saved predictions, `python3 cycle_validation.py` reconstructs the scores, decisions and report without inference.

[Protocol](protocol.md) · [Scorer](../../referee.py) · [Raw 4B](4B.json) · [Raw 7B](7B.json) · [Scores](results.json) · [Local tests](../../cycle_review.py) · [Local 4B](local-4B.json) · [Local 7B](local-7B.json) · [Decision](decision.json)
