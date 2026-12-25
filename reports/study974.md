# 974 • Ask mode with four answers

23 December 2026. $0, cloud CPU only. [Plan, locked first](../research/study974.md). Code, analysis and writing were AI-assisted. The installed app is unchanged.

**Result.** With three number lists, Ask mode gave no wrong answer on 136 groups from listed models. It named the exact version for 30, a short list for 32, the company for 38 and said unknown for 36. Unlisted models got a wrong version or company in 19 of 263 groups. All of this is API data. Real chats are harder, see below.

## Test, scored once after the cut-offs were committed

*Evaluation set*: the source's own held-back replies, with question wordings that are not in training. *Replaced batches*: replies the source later swapped out, mostly from other routes or dates, with the same questions as training. No list in either is in the training file. Groups of three:

| Models | Answer | Evaluation set | Replaced batches |
|---|---|---:|---:|
| Listed | Exact, right | 21 | 9 |
| | Short list, right | 14 | 18 |
| | Company, right | 14 | 24 |
| | Any wrong answer | 0 | 0 |
| | Unknown | 20 | 16 |
| Older releases of the six companies | Company, right | 34 | 48 |
| | Wrong version or company | 4 | 9 |
| | Unknown | 21 | 44 |
| Other companies | Wrong version or company | 1 | 5 |
| | Unknown | 66 | 31 |

With one list, listed models got a wrong answer in 15 of 425 cases, and 135 were unknown. If forced to name one version, three lists were right for 112 of 136. [All results by model](test974.json).

The evaluation set has two to four groups per listed model and the replaced batches cover six listed models, so per-model figures are weak. Most unlisted models in the test are in training as unlisted examples. That makes this easier than meeting a new one.

## Kimi

Both Kimi chats from the owner come out as unknown. The likely cause is thinking. The Kimi K3 and K3.1 Pro examples were collected with thinking off, and the chats had it on. In Kimi K3.2 Flash, the one Kimi model sampled at two levels, repeated numbers fall from 13.6% at low to 1.5% at max. The owner's two lists have 1.3% and 1.7%, against 7.9% in the Kimi K3 examples. The nearest match for the Kimi K3 chat is SWE-2.1, whose examples were collected at its Max setting. This fits but does not prove it. The free data has no Kimi K3 or K3.1 Pro lists marked as thinking.

## The owner's eight chat lists, already seen before the lock

| Chat | Lists | Answer |
|---|---:|---|
| GPT-6.3 Astra | 3 | Short list with the right version third |
| Gemini Helium | 1 | Company, right |
| Claude Opus 5.6 | 1 | Unknown |
| DeepSeek V4.1 Flash | 1 | DeepSeek V4.1 Flash 1214; the app's update is not known |
| Kimi K3.1 Pro | 1 | Unknown |
| Kimi K3 | 1 | Unknown |

## Pure chance looks like GPT

Lists from a random number generator were named GPT-6.2 Sol in most of 60 trials. A check now says "computer-made" for typical generator output. It was added after the test and changes none of the three-list test groups. The GPT chats sit close to that border, so "right company" for GPT is weaker evidence than for the others.

## Page

`mira/ask/page` is a small page that runs in the browser. Its answers match Python in `tests/test_ask974.py`. Lists stay in the browser.

## Next

1. Kimi lists from chats with thinking on, some for training and some kept for testing.
2. A fresh test on real chats, three lists each. None exists yet.

## Reproduce

`python -m mira.ask.decide tune FILE`, `... build FILE`, then `python -m mira.ask.test974 CLONE`, with Dubias at commit `567fb2bf8c38` and its history.
