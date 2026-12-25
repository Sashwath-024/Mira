# MIRA
**Model Identification through Response Analysis**

**New here, person or AI? Read [START-HERE.md](START-HERE.md) first.** It says what works, what failed and what to do next. The links below are the older history.

Adaptive Black-Box Identification of Large Language Models Using Behavioural Fingerprinting

**Cross-publisher study** • [Latest findings](reports/diverse.md) | [Private Diversity Lab](docs/diverse.md) | [Matched comparisons](reports/diverse-tables.md)

**Five-family neural study** • [Results and cross-publisher failure](reports/atlas.md) | [Private noncommercial lab](docs/atlas.md) | [Comparison tables](reports/atlas-tables.md)

**One reply** • [Open the local research preview](docs/single.md) | [Results and limitations](reports/single.md) | [Comparison table](reports/single-tables.csv)

**External research** • [ATLAS, LLMmap and TuringBench comparison with MAABench results](reports/maa.md)

**Pilot 12** • [Live local results and external replay](reports/pilot12.md) | [Personal three-app comparison](docs/pilot12.md)

**Pilot 11** • [GPT, Claude and Gemini research replay](reports/pilot11.md) | [Interactive results](reports/pilot11.html) | [Reproduction](docs/pilot11.md)

**Latest local preview** • [MIRA 10 guide](docs/pilot10.md) | [Four-question results and expanded lab](reports/pilot10.md) | [Progress](docs/roadmap.md)

**Frontier program** • [Phase plan and decision gates](docs/frontier-plan.md) | [Candidate review queue](catalogue/frontier-review-2026-12-16.csv) | [First separate acquisition](reports/frontier-intake.md).

**Research preview** • [Try MIRA locally](docs/pilot8.md) | [Pilot 8 results and limitations](reports/pilot8.md)

**Optional second check** • [Pilot 9, training explained and frontier intake](reports/pilot9.md). Launch Start MIRA 9.cmd.

Previous milestone • [Pilot 7 rejection and selection](reports/pilot7.md) | [Curves](reports/pilot7-curves.svg) | [Tables](reports/pilot7-tables.md) | [Frontier intake](reports/frontier-pilot7.md) | [Reproduce Pilot 7](docs/pilot7.md).

Previous milestone • [Pilot 6 decision](reports/pilot6.md) | [Per-model recall](reports/pilot6-recall.svg) | [Tables](reports/pilot6-tables.md) | [Reproduce Pilot 6](docs/pilot6.md).

Previous milestone • [Pilot 5 instruction transfer and rejection](reports/pilot5.md) | [Accuracy curves](reports/pilot5-curves.svg) | [Tables](reports/pilot5-tables.md) | [Reproduce Pilot 5](docs/pilot5.md).

Previous milestone • [Pilot 4 results](reports/pilot4.md) | [Interaction curves](reports/pilot4-curves.svg) | [Comparisons](reports/pilot4-tables.md) | [Reproduce Pilot 4](docs/pilot4.md).

Previous milestone • [Pilot 3 multi-response results](reports/pilot3.md) | [Accuracy curves](reports/pilot3-curves.svg) | [Reproduce pilot 3](docs/pilot3.md).

Earlier work • [Five-model controlled pilot](reports/pilot2.md) | [Statistical tables](reports/pilot2-tables.md) | [Reproduce pilot 2](docs/pilot2.md). The instructions below cover the original two-model smoke run.

MIRA is a general-purpose attribution research project for verified, lawfully usable model revisions. Start with [status](STATUS.md), [actual pilot results](reports/smoke-v1.md), [research protocol](research/protocol.md) and [roadmap](docs/roadmap.md). The [Phase 0 report](reports/phase-0.md), [76-configuration catalogue](catalogue/agent-2026-12-12.csv), [source key](catalogue/README.md) and [literature register](research/literature.md) are historical research inputs. The pilot uses a [separate local manifest](catalogue/local.json).

## Reproduce the existing local run

PowerShell, from MIRA. The project interpreter is isolated. No activation or API key needed.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m pip check
& $python -m unittest discover -s tests -v
& $python -m mira.plan
& $python -m mira.audit
& $python -m mira.reproduce
```

The plan command preserves the Phase 0 cost scenario. Audit reads the local smoke database and verifies artifacts. Reproduce compares the most recent two run directories. The private database, raw answers, weight cache and checkpoints are deliberately absent from Git. Do not send them to remote services. The original unit tests still work on standard Python without ML libraries. Optional training tests skip outside the ML environment.

## Rebuild on a clean Windows checkout

Tested CPython 3.15.3 x64 and SQLite 3.53.4. The lock records installed versions for this Windows CPU environment. Verify repository origin and dependency versions on a new host. Use a clean directory. The first two installation steps and fetch need internet. No remote inference.

```powershell
python -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install --only-binary=:all: --no-deps --index-url https://download.pytorch.org/whl/cpu "torch==2.15.0+cpu"
& $python -m pip install --only-binary=:all: -r requirements-win-cpu.txt
& $python -m pip check
& $python -m mira.fetch
& $python -m mira.smoke
& $python -m mira.audit
& $python -m mira.baseline
```

Fetch uses curl and pinned digests for about 1 GB. Generation requires the original local configuration and uses CPU FP32. The smoke command resumes missing cells at the same Git revision. Use a separate clean checkout for a new collection on a different revision. Do not overwrite a partially downloaded or incompatible artifact. Inspect any .part file first. The original run is archived under data/smoke-v1.sqlite locally. Diagnostics always retain failed blocks, never train production weights and create a fresh runs/diagnostics-* folder with predictions and nine safetensors checkpoints. Rerun baseline and then reproduce for comparison. For interruption use `python -m mira.baseline --resume diagnostics-<run-number>` in the same environment. Recovery is at completed fold/seed boundaries. An unfinished fit restarts. The optional `python -m mira.censor` was a one-time diagnostic on capped generations and refuses to replace its existing file.

## Research controls

[Source rights](research/access.md) • [Decisions](docs/decisions.md) • [Tooling review](docs/tooling.md) • [Reviewer notes](research/smoke-review.md) • [MIRA-DB schema](mira/schema.sql).

No trained user-facing attribution service. Code generation is stored as untrusted text. No uploaded program is executed. The research smoke database is separate from future studies. Status flags are declarations, never proof of consent, provider identity or license. The custodian must keep final material outside this workspace.
