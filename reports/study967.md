# 967 • a filter that hard sources cannot loosen

23 December 2026. $0 spent, one laptop. [Plan](../research/study967.md). Code, comparisons and writing were AI-assisted.

**Result.** The new filter undoes most of the damage from 966. On ten releases MIRA had never seen, it gave a known name to 30% of replies, against 45% with the 966 rule. That is still too many, and it is no better than the 965 rule there. The installed default stays unchanged.

The classifier is the 966 mix. The filter is a set of boosted trees reading score summaries from both the 966 and 965 systems. It won on calibration rows, and its cut ignores Terminal-Bench.

## Ten fresh releases, scored once

| Rule | Wrongly named |
|---|---:|
| 966 | 1,278/2,829 |
| **967** | **854/2,829** |
| 965 | 817/2,829 |

By release for 967: Step 5 203/246, ERNIE 5.5 Flash 199/300, Inkling 2 Small 116/295, MiniMax M4 113/300, MiMo V2.6 Pro 111/313, Ling 3.2 Flash 78/315, Nemotron 3.5 Super VL 15/309, Qwen 3.7 Flash 14/317, Muse Spark 1.3 5/128, Seed 2.1 Turbo 0/306. The [964](study964.md) confirmation set gave 10%. That set was easier, with more older relatives of trained releases. All ten come from SpeechMap and say nothing about coding.

## Development evidence

| Test | 965 | 966 | 967 |
|---|---:|---:|---:|
| AgentLogs, older models accepted | 104/1,440 | 727/1,440 | 148/1,440 |
| Coding benchmarks, held releases accepted | 98/637 | 418/637 | 170/637 |
| SpeechMap, new families accepted | 434/1,326 | 655/1,326 | 465/1,326 |
| SpeechMap, siblings accepted | 377/2,151 | 732/2,151 | 401/2,151 |
| Pareto Rail, unlisted accepted | 14/21 | 13/21 | 13/21 |
| Known kept, AgentLogs | 9/33 | 32/33 | 14/33 |
| Known kept, SpeechMap | 8,617/9,799 | 9,250/9,799 | 8,704/9,799 |
| Known kept, Pareto Rail | 59/60 | 60/60 | 60/60 |

On AgentLogs the classifier gets 18/33 right, but only 5 of those survive the filter. On Terminal-Bench calibration the filter keeps 52% of known replies.

## Next

The filter needs outside replies from more makers, above all new ones. Any that come from the ten releases here are no longer fresh.

## Reproduce

`reject967`, then `collect962 --confirm2`, `bank962 --confirm2` and `reject967 --confirm`. The SWE-rebench files read by `collect966` must first be saved as `data/agent966/neb-*.parquet` from the pinned revision.
