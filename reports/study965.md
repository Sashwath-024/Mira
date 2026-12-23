# 965 • training on coding replies from many publishers

23 December 2026. $0 spent, one laptop. [Plan and amendment](../research/study965.md). Code, comparisons and writing were AI-assisted.

**Result.** The new system is better on coding from trained and research sources and rejects older coding models far more often. It loses some accuracy on the main source. It still fails on most listed models in unfamiliar coding projects. The installed default stays unchanged.

## Data

260 pinned Hugging Face datasets with open licences gave 3,627 distinct replies from 67 publishers: Claude Code, Antigravity, Pi, Codex and generic logs. [Counts, licences and revisions](collect965.json). Labels are what each log records and are not independently attested. Listed models are uneven. Claude Opus 5.5 and Gemini 4 Neon make up most of the training replies. Seventeen of the 32 labels have ten training replies or fewer, and twelve of those have none.

## Choice

The 65% encoder and 35% network mix won on four calibration sources: 0.701 mean exact, against 0.603 for the 963 mix. New-publisher calibration has only 79 known replies from four owners.

## Exact version

| Test | Known | 963 mix | 965 | Always the commonest label |
|---|---:|---:|---:|---:|
| **Final publishers, scored once** | 141 | 72 | **81** | 77 |
| Test publishers | 197 | 82 | 98 | 87 |
| Team coding | 1,196 | 740 | 894 | 297 |
| Research replies | 26 | 18 | 23 | 17 |
| Neon and controls | 5 | 1 | 4 | 3 |
| GPT-6.1 Sol coding | 10 | 0 | 5 | 10 |
| AgentLogs | 33 | 5 | 3 | 19 |
| SpeechMap | 9,799 | 7,787 | 7,361 | 324 |
| BullshitBench | 1,492 | 969 | 996 | 68 |
| Yale physics | 4,098 | 1,103 | 1,154 | 1,031 |
| Same forms, 20 versions | 200 | 26 | 13 | 10 |

**Barely ahead of the old models on the final set.** Study 954 got 79/141 there and 960 got 67. On the 146 test-publisher replies from the 20 older labels, 954 got 48, 960 got 40 and 965 got 97.

**The final test does not show general skill.** It has four owners. The system got Claude Opus 5.5 right 76/77 times and Gemini 4 Neon 5/5, but GPT-6.3 Astra 0/49 and GPT-6.2 Astra 0/10. Always answering Opus 5.5 would score 77/141. With owners weighted equally the score rose from 53% to 75%, with a 95% interval of 25% to 100%.

On AgentLogs, 954 scored 10/33 and 960 scored 15/33. That regression is not fixed.

## Unlisted models wrongly given a known name

| Outside replies | 963 mix, refitted 964 rule | 965 |
|---|---:|---:|
| AgentLogs, older versions | 845/1,440 | 104/1,440 |
| Yale, Qwen 3.8 27B | 682/1,017 | 187/1,017 |
| Muse Wonder, team coding | 106/110 | 86/110 |
| BullshitBench, held releases | 296/792 | 234/792 |
| SpeechMap, new families | 348/1,326 | 434/1,326 |
| SpeechMap, siblings | 334/2,151 | 377/2,151 |
| Final publishers | 3/3 | 3/3 |
| Eight 964 confirmation releases, SpeechMap | 247/2,409 | 282/2,409 |

The rule keeps 88% to 92% of known calibration replies per source. It keeps 121/141 known final replies, 81 of them correct. On Yale it keeps only 1,698/4,098 known replies. The 963 column differs slightly from [964](study964.md) because its fitting wrongly included held releases. See the correction there. [Recheck](confirm965.json).

## Limits

Every row except the final one is development evidence. The final owners are now exposed. Coding logs name the model configured by the user or tool. Replies containing contact details, long tokens or model names were dropped, which removed a large share.

## Next

Balanced coding replies for GPT, Kimi, Qwen and DeepSeek. The present open logs are mostly Claude Opus 5.5 and Gemini 4 Neon.

## Reproduce

`collect965`, `bank965`, `train962 --trace`, `encoder965`, `score965`, then `score965 --final` and `confirm965`. The collector reads a pinned local index of dataset revisions, listed in the collection report.
