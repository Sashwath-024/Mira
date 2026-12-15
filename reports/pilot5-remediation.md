# Completion remediation | 15 December 2026

**The replacement protocol passed. The historical plain interface remains unsuitable.** The [engineering lock](../research/pilot5-repair.md) preceded 768 local replays. No replay entered fitting, calibration, search or assessment. The [paired counts](pilot5-remediation.json) include all failures. [Batch hashes](pilot5-repair.json) link to the separate private archive. Prior studies retain their original accounting.

| Deployment and prior mode | Original usable | Capped at 384 | Changed retry prefix | New usable |
|---|---:|---:|---:|---:|
| LFM350 native | 486/512 | 4 | 22 | 511/512 |
| Smol360 plain | 24/32 | 4 | 4 | 32/32 |
| Qwen500 plain | 11/32 | 17 | 4 | 32/32 |
| Coder500 plain, passing control | 31/32 | 1 | 0 | 32/32 |
| LFM350 plain | 24/32 | 1 | 7 | 32/32 |
| LFM700 plain | 9/32 | 17 | 6 | 31/32 |
| Qwen1500 plain | 28/32 | 3 | 1 | 32/32 |
| Coder1500 plain | 17/32 | 11 | 4 | 32/32 |
| Granite2B plain | 12/32 | 20 | 0 | 32/32 |

### What failed

* The first 192-token allowance was exhausted 133 times. Of those, 78 remained capped at 384. Of the completed retries, 48 changed the original prefix. The original rule rejected them to avoid treating an incompatible restart as a continuation. Even with fixed seeds, batch scheduling and numerical variation can change sampled output. We did not identify a unique mechanism for divergence.
* On the 74 capped raw role-template answers, 39 contained a new line starting with a role marker. Granite accounted for 19 and LFM700 for 15. A generated marker is consistent with continuing a transcript. Unmarked failures included repetition and lengthy explanations. Treating a first paragraph as a correct answer would introduce a format-dependent censoring rule.
* Fifteen of 26 native LFM350 losses involved difficulty tasks and six involved edge cases. Losing these preferentially can make results appear stronger on difficult tasks and remove distinguishing errors. A failed completion is not a capability score.

### What changed

Keep all tasks, settings and seeds. Use one 768-token allowance. Preserve natural EOS and each model's turn boundaries. For the former plain condition, put both instructions and question inside the native user turn. Native LFM350 review sees the actual answer from its new run. This is a matched task replay with multiple engineering changes. It does not isolate each change's causal effect.

The same 768 slots produced 642 usable answers before and 766 after. All 126 prior losses recovered. Two fresh failures occurred, one native difficulty and one folded priority prompt. Only four newly usable generations exceeded 384 output tokens, all native. Aggregate prompt plus completion cost fell from 142,533 to 85,415 tokens including retries. The new study uses one 512-token allowance and checks its own completion independently.

The 95% screen limits observed missing evidence to five slots per hundred in every declared stratum. The 32-task strata are small. Even 32/32 has an exact two-sided 95% binomial lower bound near 89% assuming independence. Treat this as a decision to attempt the next study, separate from evidence of a guaranteed long-term completion rate.
