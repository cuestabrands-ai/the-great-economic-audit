# The Great Economic Audit

**Public research drafts · independent human review pending · autonomous publication disabled**

We check specific claims from published economics research, show the calculations and ask what would change the conclusion. Every report considers hard money, Austrian economics and Bitcoin. Each perspective includes a proposed test and evidence that would challenge it.

| Audit | What the evidence supports | Scope |
|---|---|---|
| [010 · Do falling prices mean falling living standards?](audits/010.md) | Output per person rose in 85 of 105 deflation windows. The growth gap depended on the dates. | Five-year intervals in 18 economies, with a separate USD, gold and BTC basket comparison. |
| [009 · Low rates, booms and crashes](audits/009.md) | Rate cuts preceded faster mortgage and housing growth. The later crisis signal was uncertain. | Observed short rates, 1,470 level windows and 1,443 cut windows. Separate collateral stress test. |
| [008 · Debt and negative real rates](audits/008.md) | Six complete country rows reconcile. Japan’s subperiods imply 15 negative-rate years versus 18 for the full interval. | An unresolved table check and a separate US investor-return comparison. |
| [007 · Who gains from surprise inflation?](audits/007.md) | All 18 simulated group estimates reconcile. Young borrowers and older savers can experience opposite effects. | Historical 1989 balance sheets, hypothetical inflation, no household microdata rerun. |
| [006 · Can savers still afford the basket?](audits/006.md) | Cash lost purchasing power in 32 of 32 windows, bills in 13, gold in 12, BTC in 13 and an I bond proxy in 10. | US CPI-U, overlapping 12-month windows ending May 2022 to December 2024. |
| [005 · Bitcoin, gold and USD](audits/005.md) | BTC had fewer losing one-year windows than gold, with deeper losses in the worst year. | US CPI and monthly averages, December 2014–December 2024. |
| [004 · Credit booms and crises](audits/004.md) | Faster credit growth preceded more crises. The later investment reversal was uncertain. | Updated 18-economy panel. No identified monetary policy shock. |
| [003 · Gold and industrial recovery](audits/003.md) | The earlier exit group accumulated 29.24 more log points of industrial growth over 1932–35. | Two groups from one interwar table. Selection into exit remains unresolved. |
| [002 · Money growth and inflation](audits/002.md) | The chart gives r = 0.9504, falling to 0.8874 without the five fastest money growers. | Figure-to-table consistency, without original IMF data. |
| [001 · Public debt and growth](#001--debt-and-growth) | A reconstructed negative mean becomes positive under a different sample and weighting scheme. | Two linked publications using one processed dataset. |

[Research agenda · Monetary systems](audits/agenda.md)

## External validation and release decision

[Latest validation · 216 fresh papers](validation/v4/README.md) · [Earlier 192 papers](validation/evidence.md) · [Original 96 papers](validation/README.md) · [Scoring criteria](validation/protocol.md)

**Release held.** The models agreed on 54 of 216 papers and matched the reference on 52. Accepted accuracy reached 96.3%, but coverage reached only 25%. Just two of 24 null cases passed. Five of ten local interpretation checks passed, with both hard-money and both Bitcoin checks held for review.

The latest reviewers prioritize evidence that mentions both the treatment and outcome, look for explicit null results and rotate choices for each paper. The benchmark uses externally produced machine-assisted labels. The local role checks test interpretation of short summaries. Neither replaces independent human review.

## Reproduce 009 and 010

Read the [design](audits/cycle-plan.md), [full tables](audits/cycle-tables.md) and noncommercial terms in [004](audits/004.md) and [005](audits/005.md). These are empirical extensions. Codex selected the specifications, wrote the code and drafted the reports.

Using the Python environment below, run `sh run-cycles.sh` to rebuild both ledgers, check the counts separately and generate the charts and sensitivity tables. If starting without the 004 and 005 inputs, first run `sh setup.sh` for the pinned protocol tool and `sh run-extensions.sh`. Dynamic source revisions can trigger hash failures. Inspect any differences before changing the source vintage.

For optional noncommercial validation on Apple Silicon, `sh run-cycle-review.sh` installs pinned MLX packages, downloads two model snapshots and the benchmark, and executes the external and local reviews. To rescore the saved predictions without inference, install the [pinned checkout](validation/methods.md) and run `python3 cycle_validation.py`. [Numerical checks](check_cycles.py) · [Review protocol](validation/v4/protocol.md) · [Reviewer code](referee.py)

## Reproduce 006–008

Install Python 3.14, pip, Git, curl and Poppler with pdftotext. Use the pinned Python packages with `python3 -m venv .venv` and `.venv/bin/python -m pip install -r requirements.lock`. Run `sh run-savers.sh`. This also retrieves inputs from 004 and 005 as needed. Review the [data terms](audits/004.md) first. The scripts verify hashes, recompute the three ledgers and graphics, and run a separate numerical cross-check of 006. Dynamic sources may change. Investigate mismatches before accepting a new data vintage. No investment account records enter the analysis.

[Audit plan and original source fingerprints](audits/saver-plan.json) · [Calculations](savers.py) · [Second implementation](verify_savers.py) · [Reviewer decisions](validation/v3/decision.json)

The I bond rates are hand-transcribed cohorts, while the two paper tables are read using layout-aware PDF extraction. Codex selected the questions, interpreted the sources, implemented the tests and drafted the reports. The local review models do not set the numerical results. For noncommercial evaluation, `sh run-evidence-review.sh` requires Apple Silicon and downloads both pinned MLX models and the benchmark. With the external data checkout in place, `python3 evidence_report.py` rescores the committed predictions without running a model.

## Reproduce 004 and 005

These are empirical extensions. The authors’ full replication packages were not rerun. Codex selected the studies, wrote the calculations and interpretations, and designed the local reviewer challenges. The external benchmark labels came from EconCausal. All studies cover the hard-money, Austrian economics and Bitcoin perspectives, including evidence gaps.

Read the noncommercial terms and acknowledgments in [004](audits/004.md) and the input notes in [005](audits/005.md). Install the Python environment with `python3 -m venv .venv` and `.venv/bin/python -m pip install -r requirements.lock`. Then run `sh run-extensions.sh`. It fetches public data into the ignored .inputs folder and checks the frozen hashes. A changed source must be investigated before rerunning. [Research plan](audits/next-plan.json) · [Coverage change](audits/coverage.md) · [Code](extensions.py)

The full test suite needs the debt, monetary, extension and savings setup scripts, plus the external benchmark checkout. The optional model runs can be skipped when rescoring the saved predictions. Run `.venv/bin/python -m unittest -v` once local dependencies and inputs are available.

## Reproduce 002 and 003

Run `sh setup.sh` for the base environment, then `sh run-monetary.sh` with Poppler’s pdftocairo on PATH. Run `.venv/bin/python -m unittest test_monetary -v` to check these two results. This requires a network connection for setup and input downloads. The computation itself runs locally. The vector extraction is sensitive to Poppler versions. If a hash or marker count fails, investigate the source or parser before changing the frozen comparison.

[Input protocol](audits/plan.json) · [Results](audits/results.json) · [Reviewer evaluation](audits/review.md) · [Source and methods](monetary.py)

Codex wrote the calculations and interpretations, selected the articles, extracted published figures and checked the table transcription. LangGraph runs the numerical studies independently. The optional local AI reviewers see only the summaries. They cannot change the numbers, publish, contact authors or expand their work queue. Run `sh setup-reviewers.sh` to compare both models locally on Apple Silicon. The earlier setup-model.sh belongs to 001.

**Corrections.** Please open a GitHub issue with the audit number, source page, exact quantity and a reproducible calculation. Keep confidential data out of issues. Findings concern the listed checks only. No inference of intent is made.

## 001 · Debt and growth

[Read the first audit](index.html) · [Review the evidence](results.json) · [Inspect the research protocol](protocol.json)

This public-facing research draft tests a published numerical dispute over high debt. Two papers use related evidence. This is one retrospective pilot, not two independent confirmations. Independent human review is pending.

## Reproduce locally

Tested on Apple Silicon with Python 3.14.6, git, curl and pip. Use a fresh directory. Inspect the pinned dependencies and scripts before installing.

```sh
sh setup.sh
.venv/bin/python report.py
.venv/bin/python -m unittest test_audit -v
```

Setup downloads two GitHub checkouts and the processed data, then runs the calculations. After setup, rerun offline with `.venv/bin/python audit.py` before rebuilding the report. Installers require network access. The full fresh-machine bootstrap has not been independently tested. Use only the tracked repository files for public review. Never publish the parent directory, local environments, raw downloads or model drafts.

## Audit scope

The two target publications are [Reinhart and Rogoff (2010), Figure 2](https://doi.org/10.1257/aer.100.2.573) and [Herndon, Ash and Pollin (2014), Tables 4–5](https://doi.org/10.1093/cje/bet075). The numerical targets are the latter’s Table 5, high-debt column, nine calculation rows. The first study’s original printed mean was also checked against the [authors’ 2013 correction, Table 1](https://carmenreinhart.com/wp-content/uploads/2020/02/36_data.pdf). This is a reconstruction using [Steven Miller’s processed CSV](https://github.com/svmiller/reinhart-rogoff/blob/df65a65598badf201efa358b882516204f64dc39/RR-processed.csv) and [provenance notes](https://svmiller.com/blog/2020/04/reinhart-rogoff-ten-years-later-replication/). Upstream data and papers are not redistributed. Funding and conflict disclosures were not audited.

The country-year panel contains 1,171 complete debt and growth pairs. Debt is gross central government debt relative to GDP in percent. The outcome is annual real GDP growth in percent. Each four-bit ID toggles, from left to right, five-country omission, early-year exclusions, equal country weights and substitution of the documented New Zealand summary entry. The last switch deliberately supplies a reported value. It does not independently discover a transcription error. Full panel here means the available processed observations, not a balanced panel. Confirming table arithmetic cannot resolve disagreements over historical source series.

The registered target tolerance is 0.05 percentage points inclusive. We also require the MetaEconomics check. Two code paths check the endpoints using the same input. All calculations use real rows. Sensitivities change the threshold or drop a high-debt country. The two-way fixed-effects extension uses PyFixest with CRV1 clustering by country. It is descriptive. Neither causation nor a monetary regime advantage follows. The [Senate record](https://www.govinfo.gov/content/pkg/CHRG-111shrg58153/html/CHRG-111shrg58153.htm) is a manually traced example, under the 9 February 2010 statement of Carmen Reinhart.

## Components actually used

- [MetaEconomics AI Data Editor](https://github.com/MetaEconomics/AIDataEditorWorkflow/tree/3ca2fa765dc796a9a55f42ce2b2f57ddba89ba77), MIT, Anthropic PBC. The verify_printed function checks each estimate against its printed token. This is a custom port and local evidence format, not a complete upstream verification run.
- Gabriel Sekeres, [Agentic Specification Search v0.3.0](https://github.com/gsekeres/agentic-specification-search/tree/6a19bf3c70357a21eaecb205bf1c29e56ed6d805), MIT. Uses scripts/canonical_hash.py to guard a locally defined, frozen set of comparisons. No upstream agent pipeline was executed. Git history anchors the digest before computation.
- [LangGraph](https://github.com/langchain-ai/langgraph) coordinates deterministic checks. [PyFixest](https://github.com/py-econometrics/pyfixest) fits the extension. Exact Python dependencies are in requirements.lock. Each upstream project retains its license.
- Codex drafted the software, selected the papers, extracted the targets, traced the testimony and wrote the interpretations. A separate local model proposes review questions only.

## Original 001 experimental review roles

Optional on Apple Silicon with Metal access. Run `sh setup-model.sh` after the calculations or `.tools/ai/bin/python review.py` after installation. The separate MLX environment runs [Qwen3 0.6B 4-bit](https://huggingface.co/mlx-community/Qwen3-0.6B-4bit) offline after download. Five isolated prompts per paper share one model. Each receives only the focal summary. Their outputs cannot certify evidence. Review .private/reviews.json locally.

The first run produced ten questions. Three introduced unsupported populations, including one with a reversed date range. Other drafts often repeated the prompt. None was automatically incorporated. Test larger models against blinded reviewer labels before granting any additional role. The deterministic report requires all three perspectives, a proposed test and potential counterevidence. A paper without a Bitcoin comparison should state the gap, never invent a historical treatment.

## Release checklist

Obtain independent review of the arithmetic, historical data, claims, disclosures, adverse evidence and policy source. Verify current corrections, data terms and software notices. Choose a license for original code, a public contact and an author-response process before a formal release. Keep a dated change log. A new topic needs new calculation code, a frozen protocol, source locations, case-specific model prompts and review of the narrative. Do not reuse the pilot text automatically.
