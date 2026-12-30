# What independent validation means here

We used a dataset released by other researchers and fixed our scoring rules before collecting responses. No member of the project wrote the benchmark labels. This is a test of the reviewers against external answers. **No independent human referee has signed off on these audits.**

## External benchmark

**Source.** EconCausal Authors (2026), [EconCausal: A Context-Aware Economic Reasoning Benchmark for Large Language Models](https://github.com/econaikaist/econcausal-benchmark/tree/4cb97b20f693966f127ead3dd55846c461cfaed1), anonymous submission, Task 1 economics and finance, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Noncommercial research. We selected a balanced subset, excluded mixed directions, changed the prompt and rotated option order. This is a custom diagnostic. No benchmark text, answer key or full articles are republished here.

The authors used automated extraction and filters to construct labels from published studies. The external labels reflect the direction reported by the source paper, including cases without a statistically significant effect. A null label does not establish a true zero. A model can disagree with the benchmark because the supplied context omits relevant facts. The articles may appear in training data. Scores cannot measure fraud prevalence, replication success or readiness for public accusations.

**Sampling.** The input file checksums, sorting salt and prompts are in [benchmark.py](../benchmark.py). For each domain select 16 positive, 16 negative and 16 null cases from distinct paper IDs, skipping earlier selections. Four possible labels exist upstream. Our selected set omits mixed findings and provides three choices. Balanced classes make uniform random guessing correct one third of the time on average for one choice. The benchmark sample is not weighted to represent the literature.

**Models.** [Qwen3 4B Instruct 2507](https://huggingface.co/mlx-community/Qwen3-4B-Instruct-2507-4bit) and [Qwen2.5 7B Instruct](https://huggingface.co/mlx-community/Qwen2.5-7B-Instruct-4bit), 4-bit local MLX checkpoints. The second model is larger and from a different generation within the same family. Their errors may be correlated. The two model sizes do not isolate an effect of scale. Inference ran locally on Apple Silicon. Sampling was greedy with one generated token. Model snapshots are pinned. Floating-point, hardware and library differences can affect reruns.

**Masking.** Input construction selects cases by sign. Inference receives context, treatment, outcome and answer options, without the sign, paper metadata, existing answer, other model output or case ID. The external benchmark asks the models to predict a finding from context. It does not give them a full article to critique. The same paper appears in two prompts for each model. These four predictions count as one statistical unit.

| Option | First pass | Second pass |
|---|---|---|
| A | Positive | Negative |
| B | Negative | No statistically significant effect |
| C | No statistically significant effect | Positive |

The two passes use a cyclic shift. Interpret the letters according to the corresponding pass. An invalid token always blocks agreement. [4B responses](4B.json) and [7B responses](7B.json) use the first 20 hex characters of the SHA-256 of each source JSON line as an opaque lookup key. [Scorer](../score_external.py) rejoins the benchmark locally.

**Decision rule.** Only one outcome survives the automated screen when both models choose that same outcome in both positions. All others abstain. Coverage divides accepted cases by all cases. Conditional accuracy divides correct accepted cases by accepted cases. Correct share by class divides correct accepted cases by every paper of that class, counting abstentions as misses. Wilson intervals are descriptive, assuming independent papers. Shared methods or source data may make them too narrow. Our earlier two-study exercise tested simpler binary choices. Percentages from that exercise are not directly comparable.

## Study-specific checks

[The ten local questions](../audit_review.py) were written with access to the audit results. They test unsupported interpretations, including conflating realized inflation with announcement surprises. Each pair is presented in both orders to both models. These checks are deliberately separate from the external benchmark. Correct answers on these easy contrasts cannot override an external failure.

The [decision guard](../release_check.py) routes every local disagreement to human review. It cannot start discovery, widen the corpus or publish. No human endorsement, communication with authors or formal misconduct assessment is implied.

## Reproduction

Run from the repository root. On Apple Silicon, `sh run-validation.sh` fetches the external dataset and pinned models, runs both tests, then recomputes the decision. Check the terms of the upstream materials before use. To avoid model downloads, clone only the pinned benchmark into `.tools/v3/econ` using the first section of the script. Run `python3 score_external.py` and `python3 release_check.py` against the committed letter responses. No API key is required. The benchmark and model downloads are not in Git history.
