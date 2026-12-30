# Evidence reviewers · frozen evaluation

Use the prior pinned EconCausal files for noncommercial research, with the linked NBER working paper abstracts. Exclude all 96 previous paper IDs. Take 16 fresh, distinct papers per domain and sign with an abstract of at least 100 characters, by the fixed hash order in evidence_review.py. Positive, negative and statistically null findings have equal weight. Mixed findings excluded.

Rank sentences by treatment and outcome term overlap. Pass only the treatment, outcome and one matched excerpt (up to 520 characters). No target label, answer key, paper ID or other predictions. Reviewers may answer D for insufficient evidence, distinct from an explicitly null result. Freeze both pinned 4B and 7B models, greedy single-token output, two cyclic orders and the old unanimity rule. Every D, invalid answer or disagreement goes to human review. Preserve the old gates of 70% coverage, 90% conditional accuracy and 75% correct unanimous share in each class. Independent human adjudication remains required.

New inputs and a new cohort preclude attributing a score change exclusively to the reviewer upgrade. Machine-curated labels, version differences between abstracts and articles, possible contamination and retrieval misses limit interpretation. A disagreement cannot establish that a source paper is wrong.
