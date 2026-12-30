# Reviewer trial · 002 and 003

**Decision: keep the broad swarm paused.** The larger model was more accurate on this small exercise. It still endorsed unsupported monetary claims when options were reversed.

Five roles saw short summaries of each study. For each of ten questions, we presented the same two possible claims twice, reversing the order. Both runs used greedy decoding with one token for each choice. Each model also drafted ten questions.

| Model, 4-bit local MLX | Correct choices / 20 | Both orders correct / 10 | Questions eligible for human review / 10 |
|---|---:|---:|---:|
| Qwen3 0.6B | 6 | 1 | 0 |
| Qwen3 4B Instruct 2507 | 17 | 7 | 6 |

The larger model chose B in both orders for hard money in both papers and for Bitcoin in 002. Its 003 Bitcoin question assumed a contemporaneous comparison. We withheld that question. No generated model question appears as a conclusion in the reports.

This is a development exercise with obvious distractors and correlated prompts. The models share a family. These scores do not establish skill at finding errors in new articles. The comparison uses the same final prompts and decoding for both models. An earlier four-token trial mixed explanations into the letter responses. After inspecting the final questions we amended the text filter to permit M2 and require explicit later data or a counterfactual in Bitcoin questions. Eligibility was rescored on the saved outputs. Choice scores were unchanged. Eligibility measures syntax and topic coverage, not substantive correctness.

[Scored answers](review-scores.json) · [Prompts, options and model revisions](../reviewers.py) · [Scoring](../evaluate_reviews.py)

Before expanding, have independent economists label fresh blinded papers, include plausible counterclaims that favor each perspective, and require evidence locations for every material assertion. Separate model selection from final evaluation. No automated publication is enabled.
