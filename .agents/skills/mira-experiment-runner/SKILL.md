---
name: mira-experiment-runner
description: Run or resume an approved local MIRA development experiment with tracked seeds and checkpoints.
---

# mira experiment runner
Work from the MIRA repository root using the project interpreter. Read AGENTS.md and STATUS.md.
Read README.md and research/protocol.md. Verify python -m unittest discover -s tests and python -m mira.audit before python -m mira.baseline. Use an isolated run directory. Record Git revision, dataset digest, environment, device and seed. Reuse only checkpoints matching the config and input hash. Report failed runs. Smoke evaluations are pipeline checks only. Never run sealed evaluation here.
If required evidence is missing, record the gap and the smallest next check.
