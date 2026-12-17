# Frontier acquisition • 17 December 2026

**485 additional answer records, zero new training labels.** Two private provenance samples. No live inference, credentials, paid APIs, private prompts, redistribution or inclusion in Pilot 7. The [77-lead inventory](../catalogue/frontier-review-2026-12-16.csv) remains historical. These records do not measure current frontier coverage.

## Four matched historical sources

The [Open-Style Open-LLM-Benchmark card](https://huggingface.co/datasets/Open-Style/Open-LLM-Benchmark/blob/ac7c1d22c6e8c2f07f8beef09b360c8328274f9f/README.md) lists the four file labels Claude, GPT3.5, GPT4 and GPT4o. Credit Open-Style, Open-LLM-Benchmark, ARC subset, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Range receipt](frontier-arc.json) and [verification code](../mira/frontier_arc.py).

We acquired bytes 0 through 131071 of each ARC JSON file from the same pinned revision. We retained the first 80 complete open-answer entries per file regardless of grade. All four groups have exactly the same set of 80 SHA-256 hashes of UTF-8 question strings. This gives **320 records and 317 distinct answer strings**. The private derivative keeps source label, index, answer and question hash. It excludes evaluator comments, questions, answer keys and multiple-choice outputs. Only the local prefixes have been verified.

Matching question text does not establish identical instructions, dates or runtimes. These are historical publisher labels without provider receipts. The data license alone does not clear all upstream terms or confer permission to train a classifier. Use only for intake, overlap and provenance checks. No model attribution accuracy is inferred. No extraction of training labels from model self-reports.

## Three reasoning settings

Credit NVIDIA, [Nemotron-Math-v2](https://huggingface.co/datasets/nvidia/Nemotron-Math-v2), Math GPT-OSS AOPS subset, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Snapshot receipt](frontier-intake-v2.json) and [verification code](../mira/frontier_intake_v2.py).

The first 80 rows per low, medium and high_part00 split contain 240 distinct final answers and 239 distinct problem hashes. We checked row license, roles, absence of tools and empty user identification fields and excluded prompts and traces from the private derivative. The viewer endpoint returned current bytes with no immutable revision binding. The publisher attributes the answers to gpt-oss-120b. All [75 earlier answers](frontier-intake.md) recur, leaving **165 additional answers**. No identical problem occurs across all three splits. Correctness filtering removes important failure behaviour. Neither effort nor deployment is an enrolled label.

## Next decision

Prioritize provider-confirmed, unfiltered same-prompt outputs on different days with independent evidence for each snapshot and mode. Check permission for retention, training and release separately. Keep legacy benchmark data segregated to avoid contamination. Preserve the original responses that contain errors. A larger convenience sample from either of these two sources cannot resolve missing deployment receipts.
