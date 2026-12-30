# Independent test set · reviewer validation

**External screen failed. Autonomous release is blocked.** The two reviewers agreed in both answer orders on 39 of 96 distinct papers. 21 of those decisions matched the external labels. No independent human audit has been completed.

## How often did both reviewers reach a usable answer?

| Subset | Papers | Unanimous | Correct unanimous | Coverage | Accuracy when unanimous | Correct share of all |
|---|---:|---:|---:|---:|---:|---:|
| All | 96 | 39 | 21 | 40.6% | 53.8% | 21.9% |
| Economics | 48 | 24 | 13 | 50.0% | 54.2% | 27.1% |
| Finance | 48 | 15 | 8 | 31.2% | 53.3% | 16.7% |
| Positive | 32 | 15 | 11 | 46.9% | 73.3% | 34.4% |
| Negative | 32 | 11 | 9 | 34.4% | 81.8% | 28.1% |
| No significant effect | 32 | 13 | 1 | 40.6% | 7.7% | 3.1% |

Approximate 95% Wilson intervals across papers follow.
- Coverage ranged from 31.3% to 50.6%.
- Accuracy among unanimous decisions ranged from 38.6% to 68.4%.

## Frozen decision thresholds

| Requirement | Observed | Result |
|---|---:|---|
| Coverage ≥ 70% | 40.6% | Fail |
| Accuracy among unanimous decisions ≥ 90% | 53.8% | Fail |
| Correct unanimous share ≥ 75% in every class | 3.1% | Fail |

## Model diagnostics

Each reviewer answered the same 96 items in two option orders. The 192 choices per model are dependent. The order checks count papers.

| Model | Correct choices / 192 | Same valid prediction / 96 | Both orders correct / 96 | Both correct on null findings / 32 |
|---|---:|---:|---:|---:|
| Qwen3-4B-Instruct-2507-4bit | 93 | 85 | 44 | 1 |
| Qwen2.5-7B-Instruct-4bit | 79 | 55 | 23 | 2 |

The 7B challenger was less accurate than the 4B reviewer on this task. Of the 13 null cases with unanimous decisions, 12 were incorrectly assigned a direction. The models differ in instruction tuning and generation, so the result does not isolate model size. Keep the 7B model as a diagnostic challenger only.

## Checks specific to 004 and 005

These ten locally authored contrasts test whether the models reject an unsupported interpretation of a short evidence summary. Each cell records agreement with the intended answer across both models and both orders. A hold requires human review. These checks carry no weight in the external score.

| Role | 004 | 005 |
|---|---|---|
| Data quality | Hold | Agree |
| Identification | Agree | Agree |
| Hard money | Hold | Agree |
| Austrian economics | Agree | Agree |
| Bitcoin | Agree | Agree |

[4B case choices](case-4B.json) · [7B case choices](case-7B.json) · [Case prompts](../audit_review.py)

## What the test means

The most consequential failure is coverage of null results. Requiring unanimity can filter disagreements while still accepting the same mistaken inference twice. Do not treat agreement as evidence that an article is correct. Keep automatic screening off. The next evaluation should give reviewers actual estimates, uncertainty intervals and source locations, with independent human labels and fresh papers that were never used for prompt design.

EconCausal supplies externally curated direction labels. Predicting a finding from context does not test whether an agent can detect an error in a full paper. The two-study results in this repository rely on calculations and editorial interpretation, not reviewer votes.

[External benchmark and limitations](methods.md) · [Frozen protocol](protocol.md) · [Scores](results.json) · [Release decision](decision.json)
