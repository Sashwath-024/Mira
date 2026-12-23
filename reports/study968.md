# 968 • unlisted replies from many more makers

23 December 2026. $0 spent, one laptop. [Plan and amendment](../research/study968.md). Code, comparisons and writing were AI-assisted.

**Result.** The locked rule did not improve the filter. On nine makers MIRA had never seen, it gave a known name to 37% of replies, against 27% with the 967 rule. It does keep more correct answers. The scores underneath separate known from unlisted slightly better, so most of the damage comes from where the cut fell. The 966 classifier with the 967 filter stays the research candidate. The installed default stays unchanged.

32 releases were added to the none-of-these class and nine more to calibration. [Counts](collect968-makers.json). The retrained classifier passed the locked check, 0.6385 against 0.6370 over five calibration sources.

## Nine fresh makers, scored once

| Release | 967 | 968 |
|---|---:|---:|
| Solar Mini 4.5 | 272/322 | 304/322 |
| Ripple 65B Preview | 228/305 | 265/305 |
| Midm K 3.0 Pro | 62/302 | 82/302 |
| Beam 1.0 | 50/316 | 106/316 |
| Mercury 3 | 42/222 | 67/222 |
| LongCat 2.0 | 34/301 | 80/301 |
| Motif 3 | 20/318 | 43/318 |
| LFM 2.5 24B | 6/224 | 14/224 |
| Granite 4.2 8B | 1/311 | 4/311 |
| **All** | **715/2,621** | **965/2,621** |

Two releases supply most of the errors under 967, 500 of 715. Looked at afterwards, 294 of 322 Solar replies and at least 223 of 305 Ripple replies had a DeepSeek V4.1 Flash version as their top guess. The cause is unknown.

**Secondary comparison, added before download.** With both filters set to keep 90% of known SpeechMap test replies, 968 accepts 24% of the fresh replies and 967 accepts 29%. Area under the curve is 0.915 against 0.886. This is a gain on the same kind of text only. On BullshitBench the two are level (0.967 each). On AgentLogs, at the same retention, 968 accepts 50% and 967 accepts 46%, with only 33 known replies.

## Development evidence, each rule at its own cut

| Test | 967 | 968 |
|---|---:|---:|
| Correct and kept, SpeechMap | 6,479/9,799 | 7,056/9,799 |
| Correct and kept, AgentLogs | 5/33 | 11/33 |
| Correct and kept, Pareto Rail | 33/60 | 31/60 |
| Older models accepted, AgentLogs | 148/1,440 | 520/1,440 |
| Held releases accepted, coding benchmarks | 170/637 | 475/637 |
| New families accepted, SpeechMap | 465/1,326 | 733/1,326 |
| Siblings accepted, SpeechMap | 401/2,151 | 797/2,151 |

Before filtering, 968 names 13/33 AgentLogs replies correctly and 966 named 18/33.

## What went wrong

The plan gave Terminal-Bench an equal say in the cut, although 967 had shown that this source loosens the filter. That was a design error, noticed after the choice and before the fresh test. The choice was scored as locked.

## Next

The filter trades correct answers against false names, and more makers moved that trade only a little. Coding outside SpeechMap is the weak point and needs unlisted coding replies, not more SpeechMap. A company-only answer when the exact version is doubtful is also worth testing. The nine makers are now exposed.

## Reproduce

`collect962 --makers`, `bank962 --makers`, `train962 --makers`, `encoder968`, `reject968`, then `collect962 --confirm3`, `bank962 --confirm3`, `reject968 --confirm`.
