# MIRA-DB smoke v1 | 14 December 2026

**Stop expansion.** Collection produced the intended 96 real local generations, but only 2 of 12 parent blocks satisfied the completion rule. A classifier seeing only answer length performed better than all three scratch network runs. This is a negative engineering finding. It provides no reliable estimate for unseen deployments.

## Trace

| Item | Evidence |
|---|---|
| Design and source eligibility | 2c24112, [local review](../research/access.md), [protocol](../research/protocol.md) |
| Collector and diagnostic hyperparameters | cc6f15e, committed 13:44:43 IST before the first recorded response at 13:46:00 IST |
| Model artifacts | Both weight SHA-256 values matched the upstream LFS records. Ten JSON files matched the pinned local manifest. |
| Collection | 13:46:00–13:52:26 IST. CPython 3.15.3, PyTorch 2.15.0+cpu, Transformers 5.27.1, 4 CPU threads, float32, eager attention, deterministic algorithms. |
| Analysis | 4f2069e, then 1cd0c46 with equivalent logistic regularization syntax and fold resume. Implementation landed after generation. Exploratory only. |
| Data integrity | Full local record digest 76e57f1f0351176a4f496edeb3712712dcb47017dc023a2751efe73e117ae1f5. Stable content digest 91245148d1ef2b77bdfb2376724f7f8b503be9871651787e1f08ebc6ab002e24 excludes time and UUIDs. |
| Replication | Four fits on identical local data, including two fresh runs after security fixes at eb4f4b0. Same predictions, metrics and nine safetensors hashes. Prediction digest 38f9712160f205ac3b9ba34d22ffb0715418c0296288e92b3a6634077cb00441. This checks training reproducibility only. |

The [machine-readable aggregate](smoke-v1.json) includes fold-level confusion matrices, per-run provenance and checkpoint digests. Rows are actual classes and columns are predicted classes in 135M, 360M order. No raw responses are included.

## Collection audit

| Pinned SmolLM2 Instruct | Rows | EOS | Capped | Input tokens | Output tokens | Generation seconds |
|---|---:|---:|---:|---:|---:|---:|
| 135M | 48 | 25 | 23 | 2,784 | 2,137 | 172.870 |
| 360M | 48 | 46 | 2 | 2,784 | 1,413 | 197.011 |

Both labels covered the same 24 prompts, two draws each, under a common system message and tokenizer. Every row had distinct session ID and seed. One redundant normalized answer, zero shared normalized strings between models, zero normalized train-to-holdout matches and no cross-parent prompt flags at the 0.85 sequence similarity threshold. No input required self-identification redaction or hit the CNN byte limit. These checks cannot rule out semantic overlap.

Capped 135M responses by family were arithmetic 1, logic 1, explanation 5, writing 6, code 7 and structured 3. Both 360M caps were writing. Simple last-number, name-presence and exact JSON checks passed on 4/24 and 8/24 outputs respectively. Such checks can misread explanations. They are neither calibrated correctness measurements nor attribution features. No generated code was executed.

## Fixed diagnostic results

Each row was held out once by whole family. Folds in order are arithmetic + writing, logic + code, explanation + structured. All attempts retained. Coverage 100%, no abstention or confidence calibration. All models used answer text only. Single answers contribute 32 observations per fold and the paired arms eight. Fold cells are correct counts.

| Method | Fold 1 | Fold 2 | Fold 3 | Correct | Accuracy | Macro F1 |
|---|---:|---:|---:|---:|---:|---:|
| Majority tie | 16 | 16 | 16 | 48/96 | 50.0% | .333 |
| Length logistic | 21 | 23 | 19 | 63/96 | 65.6% | .655 |
| Character TF-IDF logistic | 16 | 15 | 18 | 49/96 | 51.0% | .425 |
| Byte CNN seed 17 | 19 | 23 | 19 | 61/96 | 63.5% | .632 |
| Byte CNN seed 43 | 16 | 16 | 16 | 48/96 | 50.0% | .333 |
| Byte CNN seed 91 | 14 | 20 | 17 | 51/96 | 53.1% | .520 |
| A1 + A2 repeated | 4 | 4 | 6 | 14/24 | 58.3% | .556 |
| A1 + B1 ordered | 3 | 5 | 5 | 13/24 | 54.2% | .521 |
| Same A1 + B1 with interactions | 5 | 5 | 5 | 15/24 | 62.5% | .619 |

Mean CNN accuracy across seeds was 55.6%. One seed predicted the first class throughout. Three seeds are three fits on the same observations. The interaction advantage over ordered concatenation amounts to two cases in one fold. The ordered and interaction arms used identical answers. The repeat arm used 4,345 tokens versus 4,516 for the changed-prompt arms including input. Only the caps match across these arms. Treat none of these numbers as evidence of superiority. Six task families, repeated draws and only one wrapper preclude useful confirmatory uncertainty claims.

## Post hoc cap replay

After the original measurements, commit c29f368 locked a diagnostic limited to the 25 capped calls. All 25 decoded prefixes matched. At 128 tokens, 14 of 23 capped 135M calls and 1 of 2 capped 360M calls had finished. By 256 tokens these counts reached 20 and 2. The 3 remaining caps affected 3 distinct blocks. Holding the originally completed calls fixed, 7/12 blocks would finish by 128 and 9/12 by 256. Neither clears the gate. This selected replay generated another 3,398 tokens locally. It adds no independent samples. It did not alter training inputs, the database or the primary measurements.

## Independent challenge and disposition

The independent review reproduced the counts and found no direct label or timing features. A post hoc diagnostic that guesses 135M whenever the cap fires and 360M otherwise would score 69/96. Termination is forbidden as a feature. The proxy signal could be truncation, verbosity or both. The task-specific intervention choice is also confounded with domain. A previous concern about the settings freeze was checked against Git. Configuration preceded collection, while evaluation implementation followed it. There was no external preregistration.

Preserve these failures. No tuning, new classes, confidence calibration, adaptive-policy performance claims or publication claims from this sample. Before a fresh pilot separate interventions from domains, use at least two intervention types per family, register common limits and an equal-visible-length sensitivity analysis, log both natural completions and caps, and hold future evidence separate. Equal visible prefixes require a prespecified treatment of short answers and coverage. The [censor check](../research/censor-check.md) is an engineering follow-up only.
