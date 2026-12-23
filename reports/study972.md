# 972 • recognising Kimi, Qwen and DeepSeek

23 December 2026. $0 spent, one laptop. [Plan](../research/study972.md), locked before fitting. **The new company encoder did not help and is not adopted. Study 970 stays the research candidate.**

## Choice on held-out sources

The rule chose the average of the 970 company network and the new encoder at weight 0.35, with nothing added for the three companies. Recall for Kimi, Qwen and DeepSeek rose from 18.1% to 19.7%, and for GPT, Claude and Gemini from 69.1% to 70.6%. Candidates that found more of the three (up to 39%) lost more than 5 points on the others and were ruled out by the plan. All 25 candidates are in [company972.json](company972.json).

## Final test, scored once after the choice was committed

1,109 replies, two publishers. "Top" is the first company guess before filtering.

| Replies | 970 company top | 972 company top |
|---|---|---|
| DeepSeek V4.1 Flash, Roller | 9/242 | 11/242 |
| Kimi K3, Roller | 37/220 | 35/220 |
| Kimi K3.1 Pro, Roller | 59/206 | 56/206 |
| Kimi K3.1 Pro, Android (3 runs) | 9/9 | 9/9 |
| Qwen 3.8 Max, Android | 0/57 | 0/57 |
| Claude Opus 5.5, Android | 39/40 | 37/40 |
| GPT-6 Astra, Android | 33/36 | 35/36 |
| GPT-6.1 Sol, Android | 44/62 | 45/62 |

On the three target companies that is 114 of 734 for 970 and 111 of 734 for 972. Task intervals overlap throughout and are in [tiers972.json](tiers972.json), with every harness.

Answers given after filtering:

| | 970 | 972 |
|---|---|---|
| Roller, listed: exact right / wrong | 23 / 14 | 21 / 13 |
| Roller, listed: company-only right / wrong | 0 / 34 | 0 / 66 |
| Roller, unlisted GLM: any name given | 18/237 | 17/237 |
| Android: exact right / wrong | 44 / 24 | 43 / 27 |
| Android: company-only right / wrong | 50 / 2 | 54 / 2 |

972 nearly doubles the wrong company-only answers on Roller. Neither version gave a single correct company-only answer there.

## What the errors look like

Roller runs each model under four harnesses. Kimi K3 is mostly called Claude under all four. Kimi K3.1 Pro is called GPT more often than Kimi under three of them. DeepSeek and GLM are mostly called GPT under Codex and Claude under the others, so the harness seems to affect the guess.

Seen after scoring, so only an idea for a new study: the version classifier put the right Kimi version first for 209 of 426 Roller replies, while the 970 company network put Kimi first for 96. It may simply favour Kimi. That needs a check on outsiders and a new final source.

## Limits and disclosures

- Roller shares its task set with the WildClawBench calibration source. Qwen has one release and one harness. Kimi on Android is three runs.
- About a quarter of the final replies are mostly Chinese. Results were not split by language.
- The first training attempt stopped within a minute. The dataset host refused a small download while a separate search was using it. Nothing from that attempt was used.
- That failure showed that the `transformers` library had been loading small code packages (`kernels-community`) from the hub in earlier encoder studies. This broke the project rule against remote model code. It is now switched off. On 200 replies the top answer agreed with the earlier scores for 99.5%, and the largest change in a log probability was 0.62. Earlier studies were not rerun.
- Only the study's own tests were rerun, not the full suite.
- Roller and Android Bench are now exposed and cannot be a final test again.

## Next

Two openly licensed sources were found but not downloaded: OpenRSI AI-Infra-Bench Logs (Apache-2.0) and Agentic Robotics Coding Traces (CC BY 4.0). Both include Kimi and DeepSeek. The second may offer several companies in one harness, which is what training lacks. Terms and layout still need checking.
