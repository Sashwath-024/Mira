# 966 • balanced coding replies from agent benchmarks

Locked 23 December 2026, after reading file names, model names and record structure, before collecting or scoring replies. Local computation, $0.

**Why.** Study 965 learned coding mostly from Claude Opus 5.5 and Gemini 4 Neon. It got 0/59 on GPT-6.2 and GPT-6.3 Astra in its final test.

**Sources.** All are pinned Hugging Face revisions with open licences. Model names come from each benchmark's configuration or log and are not independently attested.

| Role | Source | Licence |
|---|---|---|
| Training | [SWE-rebench trajectories](https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories), ed7fa382 | CC BY 4.0 |
| Training | [DogmaBench trajectories](https://huggingface.co/datasets/SEEK-Bio/DogmaBench-Trajectories), f8beb22b | Apache-2.0 |
| Calibration | [Long-Horizon Terminal-Bench submissions](https://huggingface.co/datasets/IntelligenceLab/LHTB-leaderboard), fc825edb | Apache-2.0 |
| Final test, scored once | [Pareto Rail rollouts](https://huggingface.co/datasets/paulbatum/pareto-rail-rollouts), b19e0f36 | MIT |

**Replies.** From each run, the closing message and at most two of the longest other visible agent messages of 200 characters or more. Hidden reasoning is never used. The final test uses closing messages only. Existing masks apply. Undated Qwen3.8 Max, delegated and token-capped configurations are dropped. At most 600 replies per listed model and training source, 200 per other model. Held families and releases from 962 are marked held in every source and never enter training, choice or filter fitting.

**Systems.** (a) 965 choice, (b) network retrained with the new sources added to all earlier ones, (c) encoder continued from 965 with the new sources, (d) mixes with encoder weight 0.35, 0.5 and 0.65.

**Choice.** Highest mean exact accuracy over five equal calibration sources: the four from 965 and Terminal-Bench, whose labels are weighted equally. The 964 filter recipe is refitted on the same five sources, with a cut at 90% known retention.

**Tests.** Earlier tests are development evidence. Pareto Rail is scored once after the choice is committed, for the 954, 960, 965 and chosen systems. Report exact, label-balanced and family accuracy, a constant guess, coverage and false acceptance. Intervals resample level themes.

## Amendment 1, before any scoring

The first pass kept 185 Terminal-Bench and 42 Pareto Rail replies. No reply was scored. Causes and changes:

- The masks written for personal session logs drop any reply with a code block, a decorator, a long identifier or words such as "API key". These four releases are public benchmark runs. Their replies are now cleaned instead: e-mail addresses, links, paths and strings of 45 or more characters are replaced, product names are masked, and replies with key-like strings are dropped. Replies with hidden-reasoning tags are still dropped.
- Terminal-Bench prefixes visible messages with the format labels "Analysis:" and "Plan:". Those labels are removed.
- Dated OpenAI names map to their release, and tool prefixes are removed from Pareto Rail configuration names. "codex-sol" and "codex-luna" name no release and stay excluded.
