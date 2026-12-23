# 972 • recognise Kimi, Qwen and DeepSeek on new coding text

Locked 23 December 2026, after study 971 and before fitting. Local computation, $0.

**Diagnosis.** On sources in its training the 969 company network finds Kimi, Qwen and DeepSeek (51% to 87% on SWE-rebench and SpeechMap). On coding sources it never trained on it finds 0% to 43% and mostly says Claude or GPT. Most coding publishers in training have few or no replies from these three. The version encoder sees more of the signal, 56% for Kimi on Longtail-SWE against 11%, but is not trained to name companies.

**Change.** A company encoder. The 963 encoder, which saw only SpeechMap and BullshitBench, continues for two epochs with a company loss on every licensed training source. Unlisted releases teach their own company. Companies weigh equally, then sources, then releases, with at most 250 replies per source and release. The 970 company network is refitted the same way for each fold.

**Choice, by source holdout.** Fold A trains without Longtail-SWE, ProgramBench Pro and the 965 traces. Fold B trains without the team, SWE-rebench and DogmaBench sources. Each source is scored only by the fold that never saw it. WildClawBench, Terminal-Bench and tau2 are never trained on and use fold A. Candidates: network, encoder, or their average at 0.35, 0.5 and 0.65 encoder, each with 0, 0.5, 1, 1.5 or 2 added to the log score of Kimi, Qwen and DeepSeek. The winner has the highest recall averaged over companies, then over the nine sources, among candidates whose mean recall for GPT, Claude and Gemini is at most 5 points below the network without an addition. SpeechMap and BullshitBench are shown as a check.

**Then.** Both parts are trained on all sources. The version classifier stays as in 970. The filter is refitted as in 970 with the new company score.

**Final test, read once after the choice is committed.** Roller WildClawBench trajectories (MIT, `2fc0f09b`): Kimi K3, Kimi K3.1 Pro, DeepSeek V4.1 Flash 1017 and unlisted GLM-5.3 Flash under Claude Code, Codex, DeepSeek and OpenCode harnesses. Its OpenClaw runs are left out, as that harness is in calibration. Efflora Android Bench runs (Apache-2.0, `c3ad6095`): Qwen 3.8 Max, GPT-6.1 Sol, GPT-6 Astra, Claude Opus 5.5 and three Kimi K3.1 Pro runs. At most 40 runs per harness and model, three messages per run. Only names, sizes, key names and message lengths were looked at.

**Limits known now.** Roller uses the same task set as the WildClawBench calibration source, with other runs and harnesses. Qwen has one release and one harness in the final. Qwen 3.8 Max is undated, so it counts for the company only.

**Report.** Company recall for each model and harness, 970 beside 972, all three answers, wrong names on GLM, and intervals over tasks.
