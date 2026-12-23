# 969 • exact version, company only, or unknown

23 December 2026. $0 spent, one laptop. [Plan](../research/study969.md). Code, comparisons and writing were AI-assisted.

**Result.** On a coding benchmark no MIRA version had seen, the three-answer system halved wrong version names, from 505 to 247 of 1,587, and gave 274 correct company-only answers. It also gave fewer correct versions, 291 against 389. The version classifier itself is unchanged and weak there, 481/1,587 before any filter. Exact answers were right 54% of the time, far below the 80% aimed for. No app change.

## ProgramBench Pro, scored once

1,587 coding messages from seven listed versions.

| Answer | 967 | 969 |
|---|---:|---:|
| Exact, right | 389 | 291 |
| Exact, wrong version | 505 | 247 |
| of which right company | 430 | 237 |
| Company only, right | n/a | 274 |
| Company only, wrong | n/a | 22 |
| Unknown | 693 | 753 |

- Exact answers given were right in 291/538 cases (54%), against 389/894 (44%) for 967.
- Counting any answer that names the right company, 969 is right for 802/1,587 (51%, 95% interval 49% to 52% over tasks). When it answered at all on a listed model, the company was right in 802/834 cases.
- Before filtering, the exact version was right for 481/1,587 (30%, 28% to 33%). Always answering GPT-6 Astra would get 333. The company network had the company right for 1,262/1,587 (80%, 77% to 82%), against 1,020 for the 966 mix.

| Model | Replies | Top version right | Top company right | Exact given, right | Exact given, wrong |
|---|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | 198 | 118 | 198 | 104 | 56 |
| Claude Sonnet 5.5 | 230 | 116 | 226 | 91 | 69 |
| GPT-6.1 Sol | 332 | 111 | 241 | 75 | 17 |
| GPT-6 Astra | 333 | 72 | 254 | 19 | 61 |
| GPT-6 Luna | 333 | 12 | 332 | 0 | 35 |
| Kimi K3.1 Pro | 106 | 43 | 8 | 2 | 4 |
| DeepSeek V4.1 Flash 1017 | 55 | 9 | 3 | 0 | 5 |

The company network fails on Kimi and DeepSeek coding here.

**Other companies.** Of 286 replies from Doubao, GLM-5.3 Flash and Hy4, 969 gave 133 a listed version and 42 a listed company, 175 wrong in all. 967 gave 156. **Undated Qwen 3.8 Max**, 56 replies, never got the right company.

## 15 fresh SpeechMap releases, scored once

| Replies | Answer | 967 | 969 |
|---|---|---:|---:|
| 2,437 from older releases of listed companies | Listed version, wrong | 174 | 132 |
| | Company only, right | n/a | 176 |
| | Company only, wrong | n/a | 121 |
| 932 from other companies | Listed version, wrong | 31 | 11 |
| | Listed company, wrong | n/a | 126 |

Company-only answers were right in only 59% of cases for these older releases, and 969 names a listed company more often for outsiders.

## Development evidence

| Test | | 967 | 969 |
|---|---|---:|---:|
| AgentLogs, 33 listed | Exact right / wrong | 5 / 9 | 9 / 7 |
| AgentLogs, 1,440 older | Exact wrong, company right | 148, n/a | 93, 186 |
| Coding benchmarks, 637 held | Exact wrong, company right | 170, n/a | 106, 113 |
| SpeechMap, 9,799 listed | Exact right / wrong | 6,479 / 2,225 | 5,047 / 798 |
| SpeechMap, 9,799 listed | Company right / wrong | n/a | 2,369 / 20 |
| Pareto Rail, 60 listed | Exact right / wrong | 33 / 27 | 25 / 19 |
| Yale, 4,098 listed | Exact right / wrong | 523 / 1,059 | 5 / 5 |

On calibration the new network raised company accuracy on the six companies from 56% to 69%, averaged over seven sources. [All results](tiers969.json), [counts](collect969.json), [final counts](collect969-final.json).

## Limits

ProgramBench Pro is one benchmark with its own harnesses, and all its replies come from 37 tasks. Up to three messages come from each run. Model names are recorded by the publisher and not independently attested. The 80% aim held on calibration sources and did not carry over.

## Next

The version classifier is now the limit on coding, not the filter. ProgramBench Pro is exposed and may be used for training, which would add GPT-6 Luna, Kimi K3.1 Pro and DeepSeek coding. A new final source is needed first. Both final sets are used up.

## Reproduce

`collect969`, `bank969`, `company969`, `tiers969`, then `collect969 --final`, `bank969 --final`, `collect962 --confirm4`, `bank962 --confirm4`, `tiers969 --final`. File lists are saved in `data/agent969` from the Hugging Face API at the pinned revisions.
