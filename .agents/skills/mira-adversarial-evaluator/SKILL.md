---
name: mira-adversarial-evaluator
description: Evaluate MIRA attribution robustness against benign edits, short outputs and wrapper changes.
---

# mira adversarial evaluator
Work from the MIRA repository root using the project interpreter. Read AGENTS.md and STATUS.md.
Freeze paired clean and transformed samples by group. Include whitespace normalization, paraphrase, style, length bins, code formatting, mixed sources, alternate instructions and genuinely unseen models. Use static content only. Compare per-model changes at the same call and token limits. Check for provenance strings and model-specific truncation. Report coverage changes and confounded transformations. Keep unknown labels out of fitting.
If required evidence is missing, record the gap and the smallest next check.
