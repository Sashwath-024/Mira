---
name: mira-reproducibility-auditor
description: Reproduce an offline MIRA run and check dependency, dataset and model provenance.
---

# mira reproducibility auditor
Work from the MIRA repository root using the project interpreter. Read AGENTS.md and STATUS.md.
Run git status --short, python -m pip check, python -m unittest discover -s tests, python -m mira.plan and python -m mira.audit. Compare digests with the run record, including the prompt and weights manifests. Rebuild from the locked environment in an isolated directory. Compare per-fold predictions, explain any hardware nondeterminism and report differences without overwriting originals.
If required evidence is missing, record the gap and the smallest next check.
