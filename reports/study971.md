# 971 • several replies from one session

23 December 2026. $0 spent, one laptop, nothing trained. [Plan](../research/study971.md), [all results](session971.json). Code, comparisons and writing were AI-assisted.

**Result.** Reading eight messages of a session together helps, but does not solve the version problem. The version gain from one to eight random messages is 4 to 11 points, and the version is still wrong in most sessions. For GPT, Claude and Gemini the company was right in every session with eight messages. For Kimi, Qwen and DeepSeek it was almost never right, and more messages made that worse.

## Main comparison

Random messages of one session, log probabilities averaged, over ten orders. The 966 version mix and 969 company network, which were not trained on these sources. No filter, so every session gets an answer.

| Source | Sessions | Messages | Version | Company | Constant version guess |
|---|---:|---:|---:|---:|---:|
| ProgramBench Pro | 507 | 1 | 25% | 81% | 22% |
| | | 2 | 29% | 87% | |
| | | 4 | 31% | 89% | |
| | | 8 | 33% | 90% | |
| Longtail-SWE | 600 | 1 | 26% | 45% | 20% |
| | | 2 | 31% | 45% | |
| | | 4 | 35% | 46% | |
| | | 8 | 37% | 44% | |
| Embodied First Exam | 326 | 1 | 13% | 83% | 37% |
| | | 2 | 14% | 87% | |
| | | 4 | 14% | 88% | |
| | | 8 | 17% | 88% | |

Gains from one to eight, with 95% intervals over tasks:

| Source | Version | Company |
|---|---|---|
| ProgramBench Pro | +9 points (5 to 12) | +9 (8 to 10) |
| Longtail-SWE | +11 (8 to 14) | -1 (-3 to 0) |
| Embodied First Exam | +4 (1 to 8) | +5 (4 to 6) |

The 970 system on Embodied First Exam gained 3 points on the version (-1 to 8) and 6 on the company (4 to 7).

## By model

- **Company at eight messages.** Every GPT, Claude and Gemini session was right in all three sources. The share right for Kimi, Qwen and DeepSeek was 0% to 2%, except DeepSeek on Longtail-SWE at 18%. The company averages above mostly reflect how many sessions of each company a source has.
- **The two parts disagree.** On Longtail-SWE the version mix named Kimi K3.1 Pro in 114 of 120 sessions, while the company network said Kimi in about 1%.
- **Version.** Claude Opus 5.5 went from 66% to 23 of 23 on Embodied First Exam, but reached 39% on ProgramBench Pro and 32% on Longtail-SWE. GPT-6 Luna, Gemini 4 Argon, Qwen4 Max and Kimi K3 were at 0% with eight messages.
- Averaging removes noise from single messages. Where a version is steadily mistaken for a sibling, more messages make the mistake firmer.

## Other ways to combine

Joining the messages into one text did better on Longtail-SWE, 48% on the version at eight random messages against 37%. It was close to averaging on the others, 35% against 33% and 17% against 17%, and worse for the company on ProgramBench Pro. With the longest messages, two reached 52% on Longtail-SWE against 36% for one, and eight fell back to 45%. No method is chosen from this.

## Limits

- Only sessions with at least eight usable messages count. That removed every Fable 5.2 session of Embodied First Exam and 119 of 152 for Qwen4 Max.
- All three sources had been examined with single messages before, so this is not a fresh final test.
- Coding agents only. Ordinary chats were not tested.
- The unknown filter was not tested with several messages, nor were unlisted models. Combining may also make wrong names more confident.

## Next

Repair the company answer for Kimi, Qwen and DeepSeek on new sources, since three of six companies fail there. A single message stays enough to use MIRA, and extra messages can be optional once the filter is tested with them.
