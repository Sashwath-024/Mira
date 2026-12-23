# 966 • balanced coding replies from agent benchmarks

23 December 2026. $0 spent, one laptop. [Plan and amendment](../research/study966.md). Code, comparisons and writing were AI-assisted.

**Result.** Exact accuracy rose on a publisher no version had seen, from 26/60 to 33/60, across 12 listed models. The AgentLogs regression is gone. Rejecting unlisted models got worse, so this is a better classifier with a weaker filter. The installed default stays unchanged.

## Data

11,703 distinct agent messages from four public benchmark releases. [Counts](collect966.json). Training used SWE-rebench and DogmaBench, calibration used Long-Horizon Terminal-Bench, and Pareto Rail was kept for one final test. Model names are recorded by each benchmark and not independently attested.

## Choice

The 65% encoder and 35% network mix won on five calibration sources, 0.637 against 0.594 for 965. Terminal-Bench accuracy, averaged over six models, rose from 17% to 34%.

## Final test, Pareto Rail

60 closing messages from listed models, scored once.

| System | Exact | Family |
|---|---:|---:|
| **966** | **33/60** | 58/60 |
| 965 | 26/60 | 52/60 |
| 960 | 26/58 | not scored |
| 954 | 22/58 | not scored |
| Always the commonest model | 9/60 | |

The older two versions do not know Kimi K3, so its two replies are left out for them. Averaged over nine level themes, 966 scored 53% with a 95% interval of 37% to 70%, and 965 scored 33%, 19% to 44%. All tasks are one kind, building a browser game level.

By model: Fable 5 7/9, GPT-6 Astra 6/7, Opus 5 4/8, Opus 5.5 4/8, Gemini 4 Neon 3/4, GPT-6.2 Sol 3/3, Fable 5.2 3/3, GPT-6.1 Sol 1/3, Sonnet 5.5 1/3, GPT-6.2 Astra 1/4, Fable 5.1 0/6, Kimi K3 0/2.

## Other tests, development evidence

| Test | Known | 965 | 966 |
|---|---:|---:|---:|
| AgentLogs (954 got 10, 960 got 15) | 33 | 3 | 18 |
| Research replies | 26 | 23 | 24 |
| Neon and controls | 5 | 4 | 4 |
| GPT-6.1 Sol coding | 10 | 5 | 5 |
| Team coding | 1,196 | 894 | 851 |
| 965 test publishers | 197 | 98 | 102 |
| 965 final publishers | 141 | 81 | 82 |
| SpeechMap | 9,799 | 7,361 | 7,235 |
| BullshitBench | 1,492 | 996 | 999 |
| Same forms, 20 versions | 200 | 13 | 15 |

GPT-6.3 Astra coding is still 0/49 and Kimi K3 coding 1/51. Their training coverage in coding is almost empty. Yale physics is still explained by a constant guess (1,147 against 1,031 of 4,098).

## Unlisted models wrongly given a known name

| Outside replies | 965 | 966 |
|---|---:|---:|
| Pareto Rail, final test | 14/21 | 13/21 |
| AgentLogs, older versions | 104/1,440 | 727/1,440 |
| SWE-rebench and DogmaBench, held releases | 98/637 | 418/637 |
| SpeechMap, new families | 434/1,326 | 655/1,326 |
| SpeechMap, siblings | 377/2,151 | 732/2,151 |
| BullshitBench, held releases | 234/792 | 317/792 |

One cut must keep 90% of known replies over five sources. Terminal-Bench replies look unfamiliar, so the cut dropped everywhere. The filter kept all 60 known final replies.

## Next

Rebuild the filter so that hard sources do not loosen it elsewhere. Add coding replies for GPT-6.3 Astra, Kimi K3 and Fable 5.1. Pareto Rail is now exposed.

## Reproduce

`collect966`, `bank966`, `train962 --agents`, `encoder966`, `score966`, then `score966 --final`.
