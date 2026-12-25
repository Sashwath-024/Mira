# 973 • asking one fixed question instead of reading any reply

23 December 2026. $0 spent, cloud CPU only, nothing run on the laptop. Code, analysis and writing were AI-assisted. This was a feasibility check for a plan. It was not locked in advance, and no result here is a final test.

**Result.** When the AI can be asked a question, a list of about 300 numbers "picked by instinct" identifies it far better than its ordinary writing. With three such lists, the exact version was right for 613 of 681 groups and the company for 680 of 681. **Chat apps were not tested.** That is the next thing to find out.

## Data

[Dubias](https://github.com/Ikaleio/dubias) reference file, MIT, commit `567fb2bf8c38`. 4,220 usable replies, 65 dropped as short, repeated or outside the 12 main prompt settings. It has 31 of the 32 listed models (no Kimi K2.6) and 59 unlisted ones. Replies came through APIs. Labels are what the source recorded. The raw file is not copied here.

Each of the 12 prompt settings has three question wordings, some with a system prompt. Every score is on a setting left out of training. The model, date and API route are otherwise mostly the same in training and test, which makes this easier than real use.

Method: number, position, last-digit and step statistics with a shrunken linear classifier. The settings were fixed before the first run and not tuned.

## Listed models only

| Lists | Exact version | 95% interval over settings | Right answer in top two | Company |
|---:|---:|---:|---:|---:|
| 1 | 1,657/2,090 (79%) | 76% to 82% | 1,907 | 2,042 |
| 2 | 673/776 (87%) | 84% to 89% | 747 | 774 |
| 3 | 613/681 (90%) | 88% to 93% | 665 | 680 |

GPT-6 Astra and GPT-6.1 Sol count as one answer, because the source found them inseparable and merged them. Counted apart, the exact scores are 1,566, 644 and 585.

Weakest with three lists: Gemini 4 Argon 33/48 (called Carbon), GPT-6.3 Astra 26/35 (called GPT-6.2 Sol), Kimi K3 9/12 and DeepSeek V4.1 Flash 1017 9/12. The last two rest on 12 groups each.

## Unlisted models

Whole outside companies, and older releases of the listed companies, were left out of training in turn. The cut for each setting came from the other settings.

| Aim to keep | Lists | Listed kept | Right among kept | Other companies wrongly named | Older releases wrongly named |
|---:|---:|---:|---:|---:|---:|
| 90% | 1 | 90% | 79% | 189/1,109 (17%) | 130/1,021 (13%) |
| 90% | 3 | 90% | 90% | 12/363 (3%) | 10/325 (3%) |
| 80% | 3 | 80% | 91% | 5/363 (1%) | 7/325 (2%) |

## Where it can break

An earlier run of the same method removed one condition from training for a whole group of sibling models. Three lists each:

| Trained on, tested on | Exact |
|---|---:|
| GPT low effort, low effort | 57/57 |
| GPT low effort, high effort | 93/119 |
| GPT high effort, low effort | 31/57 |
| GPT all efforts, high effort | 110/119 |
| Gemini 4 on AI Studio, same route | 24/48 |
| Gemini 4 on AI Studio, Vertex route | 60/144 |

The company stayed right in all but one of these groups. In that run GPT-6.1 Sol was still labelled GPT-6 Astra, as in the source file. Exact version therefore needs examples from the same kind of route and thinking setting as the replies being judged.

## Compared with reading ordinary replies

These are different tests, so the gap is only indicative.

- 970 names the version in 16% of new coding replies.
- The 74% on SpeechMap comes from a publisher in training. A version of the 963 system that had not trained on BullshitBench got 445/1,492 (30%) there. After training on it, 865/1,492 (58%).
- 972 names Kimi, Qwen and DeepSeek as the company in about 1 of 7 new coding replies.

Published work points the same way. [One Sequence Is Enough](https://arxiv.org/html/2611.14010v1) reports 93% from one list and 97% from five, over 51 models, without testing unknown models or chat apps. On ordinary text, [ATLAS](https://arxiv.org/pdf/2610.19583) reports 74% for five companies when both topic and version are new.

## Next

1. Collect three lists each from a few chat apps, where the app shows the model name, and score them once.
2. If they work, make "ask" the main mode and keep reading ordinary replies as a company-only fallback.
3. Lock a proper study with a fresh final set before any change to the installed app.

## Reproduce

`python -m mira.ask.screen973 dubias/data/unified_reference.jsonl`. About ten seconds on four CPU cores. Aggregates: [screen973.json](screen973.json).
