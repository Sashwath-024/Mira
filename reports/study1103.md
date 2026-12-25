# Studies 1103 to 1105 • how far can MIRA get, and with what

24 December 2026, cloud, $0. Exploratory measurements, not locked tests, except 1104, whose plan came first.

## 1. An ordinary reply does not carry the version to a new place

Same versions, one company at a time, quick word-count classifier (`mira/unified/places1103.py`). Share named exactly:

| Versions | Replies averaged | Same place, new questions | New place |
|---|---|---|---|
| 9 Claude, chance 11% | 1 / 20 | 76 / 89 | **21 / 22** (DeseretBench) |
| 7 Claude, chance 14% | 1 / 20 | 77 / 86 | **15 / 14** (Econ Beliefs) |
| 7 GPT, chance 14% | 1 / 20 | 71 / 100 | **22 / 14** (Econ Beliefs) |
| 5 Gemini, chance 20% | 1 / 20 | 77 / 97 | **43 / 45** (Econ Beliefs) |
| 4 Gemini, chance 25% | 1 / 20 | 59 / 96 | **37 / 49** (DeseretBench) |

The new places are readable: trained on half of their own questions, the same method names 58% to 100% from one reply. So the signs exist, but they are different signs in each place. More replies do not help, because the error is the same every time.

Published work agrees. Asked with no training who wrote a text, Claude Fable 5.2 named the exact version for 1 of 1,792 texts by 2026 models. Opus 5.5 named the lab for 98% of texts from OpenAI, Anthropic and Google, but Kimi K3 was called Claude at least 89% of the time ([paper](https://arxiv.org/abs/2611.26216)).

**Claude as the reader.** I (Opus 5.6) guessed the company of hidden replies from the text alone, scored once. I knew which companies were in the mix.

| Company | BullshitBench | DeseretBench | Quick classifier on the same DeseretBench replies |
|---|---|---|---|
| GPT | 6 of 6 | none there | |
| Gemini | 6 of 6 | 6 of 6 | 1 of 6 |
| Claude | 4 of 6 | 4 of 6 | 6 of 6 (it says Claude to most) |
| Kimi, Qwen, DeepSeek | 6 of 18 | **0 of 15** | 1 of 15 |
| Outside | 6 of 9 | 5 of 6 | 0 of 6 |

Small samples from one reader. One DeseretBench text appeared twice.

## 2. Number lists do carry the version

Pairs of near-twin versions, two-class test on the training pool, chance 50% (`mira/ask/pairs1103.py`). "Hidden" leaves out a whole route and thinking setting.

| Pair | 1 list | 3 lists | 3 lists, setting hidden |
|---|---|---|---|
| GPT-6.2 Sol / 6.3 Astra | 93 | 100 | 98 |
| GPT-6.2 Astra / 6.3 Astra | 91 | 98 | 98 |
| GPT-6.2 Sol / 6.2 Astra | 97 | 100 | 100 |
| Kimi K3 / K3.1 Pro | 84 | 96 | no second setting |
| Claude Opus 5.5 / 5.6, Fable 5.1 / 5.2 | 100 | 100 | no second setting |
| **Gemini 4 Argon / Carbon** | 65 | **77** | 75 |
| **DeepSeek V4.1 Flash / 1017 update** | 70 | **77** | no second setting |

**Real apps so far.** The live rules on every list the owner has pasted, leaving out the ones used for teaching: Gemini Helium and Claude Opus 5.6 exact from one reply; GPT-6.3 Astra exact from its three replies together; the "DeepSeek 4.1 Flash" chat is called the 1214 update, which the app may well be running; the Kimi K3 chat gets "Kimi K3 or SWE-2.1"; Kimi K3.1 Pro gets a short list from its two test replies. None got a wrong company. These lists were seen while the rules were made, so this is encouraging and not a test.

**One random number per fresh chat** (`mira/ask/one1103.py`, MIT data, 9 versions): 47% from one chat, 73% from five, 82% from ten, 95% from fifty, with the thinking setting hidden. A list of 300 is worth about ten chats, so the list stays.

## 3. A few fixed ordinary questions split what numbers cannot

BullshitBench has every listed company at low and high thinking, on the same 100 questions, MIT. About 30 versions (`mira/unified/fixed1103.py`):

| Questions asked | Exact | Company |
|---|---|---|
| 1 | 60 | 88 |
| 3 | 78 | 96 |
| 5 | 83 | 97 |
| 5, thinking setting never seen | 54 to 69 | 82 to 90 |

| Pair | Numbers, 3 replies | Ordinary questions, 3 replies |
|---|---|---|
| Gemini 4 Argon / Carbon | 77 | **89** |
| Kimi K3 / K3.1 Pro | 96 | **100** |
| GPT-6.2 Sol / 6.2 Astra | **100** | 74 |

So the two kinds of question fail on different pairs. Ordinary questions suffer more from a new setting, so they should only break ties, not lead. Question choice matters: questions that work at low thinking also work at high (correlation 0.77). The best five give 86% and the worst five 74% (1105, `reports/score1105.json`). **Whether this holds inside real apps is not known.**

## 4. Outside models (1104)

Outsiders still named when 70% of listed replies are kept; 70% would be no skill at all:

| Way to say unknown | Same place | DeseretBench | Econ Beliefs |
|---|---|---|---|
| Top score | 58 | 66 | 85 |
| Gap between first two | 59 | 63 | 65 |
| Extra class trained on outsiders | 27 | 67 | 82 |
| Separate listed-or-outside model | 22 | 68 | 82 |

By the locked rule the gap is the one to suggest. The real lesson is that **a filter trained on outsiders looks excellent at home and is worth nothing in a new place.** Low outsider counts in our earlier studies, measured on known sources, do not promise the same in an app.

**Two names.** The right company is in the best two for 62% and 40% in the two new places (35% and 30% for one name). When a pair is shown only for close calls, outsiders get a pair 59% and 91% of the time. So a pair helps listed models a little and does not protect against outsiders.
