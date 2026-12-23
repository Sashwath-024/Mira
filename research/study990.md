# 990 • company from the writer, not the coding app

Locked 24 December 2026, before fitting. Local computation, $0.

Renumbered from 973 after the run, because another branch had already used 973 to 981. Sampling salts and seeds in the code keep the old number.

**Why.** In [972](../reports/study972.md) unfamiliar Kimi, Qwen and DeepSeek replies were called Claude or GPT, and the guess moved with the coding app. In most training sources the app or publisher almost gives the company away, so a network can learn the setting.

**New training sources.** Roller WildClawBench (MIT, `2fc0f09b`, exposed in 972): Kimi, DeepSeek and unlisted GLM under the same harnesses. Agentic Robotics Coding Traces (CC BY 4.0, `74453daf`): Claude, Kimi K3 and DeepSeek V4 Pro on the same tasks in Claude Code, and GPT-6 in Codex. Tar archives are not opened.

**Candidates**, all on the 970 hashed features and network size:
1. `old`: the 970 recipe and sources.
2. `more`: the 970 recipe with the new sources.
3. `offset`: `more`, plus a learned offset for each source and company during training. The offset absorbs how often a company appears in a source and is dropped at prediction, so the network only learns what separates companies inside a source.
4. `release`: `more`, trained to name the release among all releases, listed or not. The company is the sum over its releases.
5. `release offset`: 4 with the offsets of 3.
Averages of any two may also be compared, as may a company encoder trained with the best recipe if the network result supports it.

**Choice, by source holdout.** A source is scored only by networks that never saw it: Longtail-SWE, ProgramBench Pro, 965 traces, team, SWE-rebench, DogmaBench, robotics, and Roller with WildClawBench (same tasks). Terminal-Bench, tau2 and Android Bench are never trained on. The score is recall per company, averaged over companies, then sources. A candidate may lose at most 5 points against `old` on the mean for GPT, Claude and Gemini. SpeechMap and BullshitBench calibration must not fall by more than 2 points.

**Then.** The winner is trained on all sources and the 970 filter is refitted with it. Exact versions stay as in 970.

**Final test, read once after the choice is committed.** OpenRSI AI-Infra-Bench Logs (Apache-2.0, `899eb3eb`): Gemini 4 Carbon, Kimi K3.1 Pro, Claude Opus 5.5, DeepSeek V4.1 Flash, GPT-6 Astra and unlisted GLM-5.3, eight tasks each, up to 30 messages per run (the closing one and others of at least 80 characters picked by hash). Only names, sizes, key names and line shapes were looked at.

**Limits known now.** The final has no Qwen, one harness per model and eight related tasks, so intervals are over tasks and will be wide. A model's app and its company cannot be separated in this final.

**Report.** Company recall for each model, 970 beside 990, all three answers, and wrong names on GLM.
