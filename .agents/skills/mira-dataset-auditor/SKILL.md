---
name: mira-dataset-auditor
description: Audit MIRA collection provenance, class balance, duplicates and split leakage before fitting.
---

# mira dataset auditor
Work from the MIRA repository root using the project interpreter. Read AGENTS.md and STATUS.md.
Run python -m mira.audit on the local smoke database. Cross-check each source against catalogue/local.json, weight digest, model card and logged settings. Count unique sessions, missing model × parent × variant × repeat cells, exact and normalized duplicates, and mixed labels. For study data build connected components over prompt similarity, project, conversation and session before splitting. Quarantine cross-split components. Never discard identical answers just because models agree. Return a blocking decision and counts without raw outputs.
If required evidence is missing, record the gap and the smallest next check.
