# 970 • more coding by the versions MIRA confuses

23 December 2026. $0 spent, one laptop. [Plan](../research/study970.md). Code, comparisons and writing were AI-assisted.

**Result.** More coding data did not make MIRA better at naming versions on a benchmark it had never seen. Before any filter it got 207 of 1,322 right (16%), against 201 for 969. Always answering GPT-6 Astra would get 366. The answers became safer. Wrong versions on listed replies fell from 404 to 204 and right company-only answers rose from 271 to 443. No app change.

## Embodied First Exam, scored once

1,759 messages from coding agents that control simulated robots, 74 task families.

| 1,322 replies from seven listed versions | 969 | 970 |
|---|---:|---:|
| Top version right, no filter | 201 | 207 |
| Top company right, no filter | 1,038 | 1,040 |
| Exact, right | 108 | 95 |
| Exact, wrong version | 404 | 204 |
| Company only, right | 271 | 443 |
| Company only, wrong | 35 | 24 |
| Unknown | 504 | 556 |

- Top version, 95% interval over task families: 11% to 21% for both systems. Averaged over versions it is 25% for 969 and 26% for 970.
- Counting unlisted models too, exact answers were right in 95/318 cases (30%, 15% to 46%), against 108/587 (18%). The aim was 80%.
- When 970 answered on a listed model, the company was right in 731/766 cases.

| Model | Replies | Top version, 969 | Top version, 970 | Top company, 970 |
|---|---:|---:|---:|---:|
| Claude Opus 5.5 | 95 | 80 | 79 | 95 |
| Claude Fable 5.2 | 31 | 22 | 18 | 28 |
| Kimi K3.1 Pro | 18 | 2 | 4 | 3 |
| GPT-6.1 Sol | 221 | 23 | 31 | 201 |
| GPT-6.2 Astra | 239 | 19 | 27 | 219 |
| GPT-6 Astra | 366 | 43 | 33 | 340 |
| Qwen4 Max | 197 | 12 | 15 | 2 |
| Gemini 4 Argon | 155 | 0 | 0 | 152 |

GPT replies are most often called GPT-6.2 Sol. Argon is called another Gemini 4 version every time or nearly so, under all three harnesses. Qwen4 Max is missed even as a company. GPT-6 Astra got 24/207 under Codex and 9/159 under Claude Code.

**Unlisted replies.** Gemini 3.8 Flash, 157 replies: 7 wrong versions (969: 29) and 101 right company answers (61). GLM-5.3 Flash, 195 replies: 15 given a listed name (68). GLM-5.3 Flash was among the unlisted models added to training, so this is not evidence about new models. Undated DeepSeek V4.1 Flash, 85 replies: never named as DeepSeek in an answer, 20 wrong names (67).

## Choice

The new mix at 0.65 won by a hair, 0.5492 against 0.5473 for 966 over eight calibration sources. [All results](tiers970.json), [counts](collect970.json), [final counts](collect970-final.json).

## Development evidence

| Test | | 969 | 970 |
|---|---|---:|---:|
| AgentLogs, 33 listed | Top version right | 18 | 9 |
| AgentLogs, 1,440 older | Exact, wrong | 93 | 3 |
| SpeechMap, 9,799 listed | Top version right | 7,235 | 7,267 |
| SpeechMap, 9,799 listed | Exact right / wrong | 5,047 / 798 | 4,051 / 327 |
| BullshitBench, 1,492 listed | Exact right / wrong | 733 / 240 | 575 / 146 |
| Pareto Rail, 60 listed | Exact right / wrong | 25 / 19 | 16 / 12 |
| 15 fresh SpeechMap releases, 932 from other companies | Given a listed name | 137 | 126 |

ProgramBench Pro is in training now, where 970 gets 1,324/1,587. The gap to 16% on a new benchmark shows how much of that is learned from the benchmark and not from the version.

## Reading

Two studies in a row found the company well above chance and the version weak on a new coding benchmark, 30% and then 16%. Adding 6,431 coding replies did not change that. A single coding message may carry too little about the version, at least for GPT and Gemini, but this study does not prove a limit. SpeechMap, with long written answers, stays at 74%.

## Next

Test whether several messages from the same session, read together, identify the version. That needs sessions kept whole, and a new final source. Embodied First Exam is exposed and must still never be used for training.

## Reproduce

`collect970`, `bank970`, `train962 --code`, `company969 --code`, `encoder970`, `tiers970`, then `collect970 --final`, `bank970 --final`, `tiers970 --final`.
