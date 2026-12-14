# Reproducing MIRA-DB pilot 2

Use MIRA as working directory. Keep private records and generated code local. No subscriptions, cloud jobs or provider keys. See [selection](../reports/pilot2-models.md) and [design lock](../research/pilot2-protocol.md). The original Windows CPU lock in the README remains the classifier environment. Collection used llama.cpp Vulkan with an RTX 4050 Laptop GPU as Vulkan1. On any different device, document a separate runtime and new data version. GPU sampling need not reproduce byte-for-byte.

## Commands

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip check
& $py -m unittest discover -s tests
& $py -m mira.pilot2.assets
& $py -m mira.pilot2.collect
& $py -m mira.pilot2.audit
& $py -m mira.pilot2.package
& $py -m mira.pilot2.evaluate
& $py -m mira.pilot2.sensitivity
```

Only the assets step needs public network downloads on a fresh checkout. The collector requires private local loopback, disabled by the default Windows sandbox in this session. It starts its own server per model and terminates it afterward. It has no remote generation endpoint. Resume missing attempts only under the same design. Do not mix hardware runs. Read every failed attempt before deciding whether a new version is necessary. The pinned file set was initially downloaded via parallel curl and verified with the assets command.

The evaluation prints a run directory name. Pass its basename to `python -m mira.pilot2.verify`. For this run it is `pilot2-1797250353898553800`. The verifier checks saved file hashes, the ZIP, prediction keys and aggregate counts. The separate sensitivity run writes runs/pilot2-sensitivity.json. Preserve a copy before modifying its method. The collector never reads sealed data. All eight task folds are development folds.

## Data dictionary

Local files live under data/pilot2/pilot2-v1. The versioned ZIP contains the same raw JSON records, direct model identifiers and templates, design, configuration, manifest hashes, index and aggregate audit. No executable or model weights are bundled. Each key contains an artifact label, zero-based parent, A/B variant, 1/2 repetition and requested generation cap. The same seed is used only when recollecting a capped cell. Template strings and prompts are linked to the recorded model revision and source file hash.

The response field is result.content. All other fields are audit-only, including termination, prompt text, filename, token counts and timestamp. selected_attempt means the first valid nonempty EOS for a cell with any retry prefix confirmed. matched_complete further requires all 20 cells in the parent. matched_strict additionally requires 32 normalized bytes for every cell. The strict text is reconstructed with the evaluator, never read from a metadata feature. The bundle retains failed attempts for traceability. Never execute or open generated code as an application. Raw data are excluded from Git and redistribution.

## Interpreting the aggregate files

Rows of each confusion matrix are actual labels, columns predicted labels, in manifest order. Family counts are [correct, total]. All single rows share a common fold map. Paired rows are decisions on a pair. The repeat control has one pair per parent and source, while ordered and interaction pool both independent draws. For the supplementary comparison only draw one A+B is used for both training and evaluation. A1+A2 repeats are never duplicated. The normalized retained panel uses the same parents as the 32-byte panel. Padded and masked CNNs share seeds. The latter ignores windows crossing the boundary. Every strict CNN input has exactly 32 bytes.
