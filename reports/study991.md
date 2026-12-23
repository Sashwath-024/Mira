# 991 • everyday paragraphs from an open pool

24 December 2026. $0 spent, one laptop. [Plan](../research/study991.md), locked before fitting. The choice was committed before the final was read, and the final was scored once.

**On short essays MIRA now finds the right company and version far more often. Kimi is still mostly missed, exact answers are still rare, and more outsiders get a wrong company name on several older tests.**

Training added 42,703 short passages from an open pool. The locked rule chose the new version mix at encoder weight 0.8, and for the company the average of the new network and the new encoder.

## Final, 6,160 replies from another publisher

| | 970 | 991 |
|---|---|---|
| **Listed versions, 1,704 replies** | | |
| Best guess has the right version | 64 | 502 |
| Best guess has the right company | 439 | 767 |
| Given: right version / wrong version | 0 / 67 | 15 / 19 |
| Given: right company only / wrong company | 52 / 81 | 94 / 207 |
| Unknown | 1,504 | 1,369 |
| **Older versions from listed companies, 3,143** | | |
| Given: right company only / wrong company | 438 / 38 | 1,554 / 33 |
| Given a version, always wrong | 157 | 74 |
| **GLM, an outsider, 1,313** | | |
| Given any name, always wrong | 213 | 184 |

Right company by best guess, with 95% intervals over prompt groups:

| | Replies | 970 | 991 |
|---|---|---|---|
| GPT-6 Astra | 48 | 38 | 47 (93% to 100%) |
| Claude Fable 5 | 623 | 286 | 492 (76% to 82%) |
| Claude Sonnet 5 | 28 | 12 | 23 (68% to 96%) |
| Claude Opus 5 | 13 | 8 | 12 (77% to 100%) |
| Qwen 3.8 Max | 535 | 25 | 138 (22% to 30%) |
| Kimi K3 | 457 | 70 | 55 (9% to 15%) |

The wrong company answers on listed replies rose from 81 to 207. Of the 207, 199 are Kimi or Qwen replies.

## Overlap found after scoring

6,348 of the final's 12,513 eligible answers were already in the pool under other uploads and were removed as planned. 339 of them had been in training. No scored text was in training, but 1,540 scored replies shared a prompt group with one that was. Without those groups the picture is the same: right version 44 to 357 and right company 320 to 537 of 1,226 ([counts](tiers991-disjoint.json)). So the final comes from a publisher whose style of prompt was partly seen, and is not fully independent.

## Other tests

Not used for training:

- SpeechMap best guess: company 8,485 to 9,014 and version 7,267 to 7,212 of 9,799. SpeechMap taught both models, on other questions.
- SpeechMap replies from new makers given a wrong name: 193 to 329 of 1,326. Fewer are wrong versions and more are wrong companies.
- Outsiders in `CONFIRM4`, new coding text: 126 to 280 wrong names of 932. Older releases of listed companies there: 163 to 388 right companies, 178 to 329 wrong answers.
- Android Bench: company 125 to 133 of 147, version 81 both times.

Roller, ProgramBench Pro and part of the trace sources are now in the training of the 991 networks, so their rows in the score file are no longer tests. WildClawBench shares tasks with Roller. The version networks do see Roller, so the WildClaw gain is optimistic. The chosen version mix would win without it.

## Why Kimi is missed

A simple linear test asked whether Kimi K3 can be told from three Claude 5 versions. 0.5 is chance and 1.0 is perfect. It scored 0.75 to 0.92 inside four pool sources and 0.77 on the final. GPT-6 Astra against Claude scored 0.98 or more. So Kimi writes much closer to Claude than the others do, but not identically, and the current reader does not pick up the difference. The network without the encoder calls most Kimi replies `other`, the encoder calls them Claude.

In the held-out `prvsiyan` source Kimi scored 0.52, which is chance, even when trained on that source. Its Kimi label may cover something different, so it should not decide anything about Kimi.

## Decision

991 replaces 970 as the research candidate for everyday text. The installed app does not change, because outsiders are named too often and exact answers are rare. Next: a larger reader, judged on Kimi against Claude as well as on overall accuracy.

**Limits.** Short essays written to instructions, not chats. No DeepSeek and no listed Gemini version. Three of the six listed versions have under 50 replies. Labels are the publishers' word, supported here by returned model IDs.

Scores are in [tiers991.json](tiers991.json) and pool counts in [collect991-pool.json](collect991-pool.json) and [collect991-final.json](collect991-final.json).
