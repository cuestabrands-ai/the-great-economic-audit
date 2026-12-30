# The Great Economic Audit

[Read the first audit](index.html) · [Review the evidence](results.json) · [Inspect the research protocol](protocol.json)

This public-facing research draft tests a published numerical dispute over high debt. Two papers use related evidence. This is one retrospective pilot, not two independent confirmations. No external release or human sign-off yet.

## Reproduce locally

Tested on Apple Silicon with Python 3.14.6, git, curl and pip. Use a fresh directory. Inspect the pinned dependencies and scripts before installing.

```sh
sh setup.sh
.venv/bin/python report.py
.venv/bin/python -m unittest -v
```

Setup downloads two GitHub checkouts and the processed data, then runs the calculations. After setup, rerun offline with `.venv/bin/python audit.py` before rebuilding the report. Installers require network access. The full fresh-machine bootstrap has not been independently tested. The release directory should include only index.html, results.json, protocol.json, README.md, protocol.sha256, source, lock files and tests. Never publish the parent directory, local environments, raw downloads or model drafts.

## Audit scope

The two target publications are [Reinhart and Rogoff (2010), Figure 2](https://doi.org/10.1257/aer.100.2.573) and [Herndon, Ash and Pollin (2014), Tables 4–5](https://doi.org/10.1093/cje/bet075). The numerical targets are the latter’s Table 5, high-debt column, nine calculation rows. The first study’s original printed mean was also checked against the [authors’ 2013 correction, Table 1](https://carmenreinhart.com/wp-content/uploads/2020/02/36_data.pdf). This is a reconstruction using [Steven Miller’s processed CSV](https://github.com/svmiller/reinhart-rogoff/blob/df65a65598badf201efa358b882516204f64dc39/RR-processed.csv) and [provenance notes](https://svmiller.com/blog/2020/04/reinhart-rogoff-ten-years-later-replication/). Upstream data and papers are not redistributed. Funding and conflict disclosures were not audited.

The country-year panel contains 1,171 complete debt and growth pairs. Debt is gross central government debt relative to GDP in percent. The outcome is annual real GDP growth in percent. Each four-bit ID toggles, from left to right, five-country omission, early-year exclusions, equal country weights and substitution of the documented New Zealand summary entry. The last switch deliberately supplies a reported value. It does not independently discover a transcription error. Full panel here means the available processed observations, not a balanced panel. Confirming table arithmetic cannot resolve disagreements over historical source series.

The registered target tolerance is 0.05 percentage points inclusive. We also require the MetaEconomics check. Two code paths check the endpoints using the same input. All calculations use real rows. Sensitivities change the threshold or drop a high-debt country. The two-way fixed-effects extension uses PyFixest with CRV1 clustering by country. It is descriptive. Neither causation nor a monetary regime advantage follows. The [Senate record](https://www.govinfo.gov/content/pkg/CHRG-111shrg58153/html/CHRG-111shrg58153.htm) is a manually traced example, under the 9 February 2010 statement of Carmen Reinhart.

## Components actually used

- [MetaEconomics AI Data Editor](https://github.com/MetaEconomics/AIDataEditorWorkflow/tree/3ca2fa765dc796a9a55f42ce2b2f57ddba89ba77), MIT, Anthropic PBC. The verify_printed function checks each estimate against its printed token. This is a custom port and local evidence format, not a complete upstream verification run.
- Gabriel Sekeres, [Agentic Specification Search v0.3.0](https://github.com/gsekeres/agentic-specification-search/tree/6a19bf3c70357a21eaecb205bf1c29e56ed6d805), MIT. Uses scripts/canonical_hash.py to guard a locally defined, frozen set of comparisons. No upstream agent pipeline was executed. Git history anchors the digest before computation.
- [LangGraph](https://github.com/langchain-ai/langgraph) coordinates deterministic checks. [PyFixest](https://github.com/py-econometrics/pyfixest) fits the extension. Exact Python dependencies are in requirements.lock. Each upstream project retains its license.
- Codex drafted the software, selected the papers, extracted the targets, traced the testimony and wrote the interpretations. A separate local model proposes review questions only.

## Experimental review roles

Optional on Apple Silicon with Metal access. Run `sh setup-model.sh` after the calculations or `.tools/ai/bin/python review.py` after installation. The separate MLX environment runs [Qwen3 0.6B 4-bit](https://huggingface.co/mlx-community/Qwen3-0.6B-4bit) offline after download. Five isolated prompts per paper share one model. Each receives only the focal summary. Their outputs cannot certify evidence. Review .private/reviews.json locally.

The first run produced ten questions. Three introduced unsupported populations, including one with a reversed date range. Other drafts often repeated the prompt. None was automatically incorporated. Test larger models against blinded reviewer labels before granting any additional role. The deterministic report requires all three perspectives, a proposed test and potential counterevidence. A paper without a Bitcoin comparison should state the gap, never invent a historical treatment.

## Release checklist

Obtain independent review of the arithmetic, historical data, claims, disclosures, adverse evidence and policy source. Verify current corrections, data terms and software notices. Choose a license for original code, a public contact and an author-response process before publication. Keep a dated change log. A new topic needs new calculation code, a frozen protocol, source locations, case-specific model prompts and review of the narrative. Do not reuse the pilot text automatically.
