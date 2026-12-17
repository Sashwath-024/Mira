# MIRA • Milestone 7

17 December 2026 • ₹0 service spend • Local active identification • **No promotion**

The new rejection rule caught 80 unknown episodes missed by the confidence baseline and lost four that baseline caught. It still accepted **88 of 168 unknown episodes**. Most of the improvement came from one small sibling. Known-model accuracy under the new tasks was low enough to rule out deploying either policy.

[Protocol](../research/pilot7-protocol.md) · [Analysis choices](../research/pilot7-analysis.md) · [Tables](pilot7-tables.md) · [All 180 operating points](pilot7-metrics.csv) · [Run receipts](pilot7.json) · [Reproduction](../docs/pilot7.md) · [Frontier acquisition](frontier-pilot7.md)

## What transferred to unseen models?

We froze the Pilot 6 ten-class character model. A separate regularized logistic detector learned what unfamiliar answers look like from 120 known episodes and 24 examples from TinyLlama and Danube. Inputs summarize score gaps, disagreement, response shape and distance from known class profiles. Thresholds used only 120 separate known calibration episodes. Both primary methods retained 108 of 120. Assessment used 56 new problem panels with two further instructions. Each panel included the same ten known and three held configurations.

| Six shared questions | Confidence | Learned detector |
|---|---:|---:|
| OLMo 2 1B accepted | 54/56 | 43/56 |
| Falcon3 1B accepted | 54/56 | 42/56 |
| SmolLM2 135M accepted | 56/56 | 3/56 |
| Unknown false acceptance | 97.6% | 52.4% |
| Known coverage | 500/560 (89.3%) | 535/560 (95.5%) |
| Accuracy among known accepts | 147/500 (29.4%) | 137/535 (25.6%) |
| Correct known accepts per known episode | 26.3% | 24.5% |
| Accepted unknowns with raw confidence ≥90% | 24 | 0 |

The primary reduction was **45.24 percentage points** with a 95% paired panel bootstrap interval of 38.69–51.79. The exact two-sided paired sign-flip p was 1.33 × 10⁻¹⁴ under method exchangeability. Fifty-one panels improved, one worsened and four tied. Each resample retained all three unknown outcomes together, stratified by instruction. These intervals describe variation over panels for these deployments. Three recurring unknowns give very little information about future model families.

The sibling accounts for 53 of 76 net gains. On the two unfamiliar lines together the new rule accepted **85/112 (75.9%)**. Even the sibling missed the operational ceiling of 5%. Known coverage shifted 6.25 points, exceeding the five-point tolerance. Selective accuracy declined 3.79 points, exceeding two. Correct accepts fell 1.79 points. The quality gate also failed. Statistical significance does not override these gates.

At an empirical 90% known coverage obtained after scoring, learned detection accepted 32, 29 and 1 episodes respectively. Simple centroid distance accepted 31, 29 and 6. The learned detector has no demonstrated advantage over distance on the two unfamiliar lines. This comparison is descriptive only. No assessment threshold was retained. Among six-answer complete cases the learned detector accepted 42/54, 42/56 and 3/51, versus 52/54, 54/56 and 51/51 for confidence. Conditioning on completion selects a different population. All primary counts include incomplete episodes.

## Which questions helped?

![Known identification and false acceptance by budget](pilot7-curves.svg)

| Six questions | Correct known | Top one | Mean tokens | Unknown FA with learned detector |
|---|---:|---:|---:|---:|
| Shared shuffled order | 154/560 | 27.5% | 582 | 52.4% |
| Global diagnostic ranking | 181/560 | 32.3% | 602 | 54.8% |
| Conventional adaptive | 205/560 | 36.6% | 619 | 55.4% |
| Adaptive emphasis on weak pairs | 211/560 | 37.7% | 619 | 49.4% |
| Diverse fixed portfolio | 202/560 | 36.1% | 618 | 50.0% |

The weak-pair strategy typically chose logic, structured output, programming and relation questions after the two shared opening prompts. It recovered 103 known episodes and lost 46 against shuffled order. Its advantage narrowed to 23 recoveries and 17 losses against conventional adaptation, a change of +1.07 points (descriptive interval −1.61 to +3.57). It lost four Coder1500 cases against adaptive and five Coder7B cases against global. The portfolio trailed adaptive. Neither met the three-point incremental benefit and source protection requirements.

The highest observed raw accuracy was **243/560 (43.4%)** with eight conventional adaptive questions. Family accuracy was 76.1%, but only 1/56 Coder7B episodes was identified exactly. All policies converged to 229/560 (40.9%) at ten. More evidence can accumulate systematic errors. The best observed raw scores under conservative 1,450 and 1,800 token caps were 197/560 and 238/560, both weak-pair. The cap simulation reserves 1,024 before every question and can leave substantial unused capacity. These comparisons are exploratory. No winning budget has been independently confirmed.

## Why exact identification broke down

[Historical replay](pilot7-diagnosis.json) reproduced the earlier unknown collapse. At eight fixed questions each exposed unknown mapped to LFM350 on 39/40 panels. At ten all 80 did, including every complete panel. The intercept for LFM350 was negative. Removing intercepts, normalizing case, whitespace and backticks, or using the closest centroid still assigned all 80 there. Dropping any one task left at least 39/40 per source. In small subsets matched to LFM350 by task, panel and approximate length (46 and 52 answers), mean LFM350 logits and distances were similar. Shared textual patterns across tasks are a plausible explanation. This evidence does not isolate a causal effect of formatting or chat templates.

[Post hoc transfer checks](pilot7-transfer.json) show a second problem. Fixed eight-question accuracy fell from 307/400 (76.8%) on the old assessment to 195/560 (34.8%) here. Median valid known response length fell from 18 to nine characters. The frozen vocabulary produced empty vectors for 2,242/5,598 valid known answers (40.1%), up from 1,292/3,993 (32.4%). These valid answers contributed only the intercept. Their inclusion followed the locked classifier. Even nonempty features can mislead. The mean Coder7B versus Coder1500 logit difference on structured output moved from +0.73 to −1.27. At ten questions 25/56 Coder7B cases went to Coder1500 and none went to Coder7B. Problems, phrasing, instruction placement and budget changed together. A controlled crossover is needed to apportion the loss. Existing operation templates recur across panels.

## Integrity and limits

The [disposable repair check](pilot7-repair.json) yielded 30/32 under the old conditions and 31/32 with explicit single-turn formatting and a 768-token allowance. Those two changes were bundled. This small screen failed to guarantee stability. The [audit](pilot7-quality.json) verified 750 runtime sessions, 800 distinct task strings and 9,920 scheduled responses. Of these, 9,883 were usable and 37 reached the limit. Danube development instruction 1 yielded 54/60 and Smol135 assessment instruction 2 yielded 265/280. Both were below 95%. No failed slot was replaced. Invalid text contributed no evidence. Nine responses matched the identity mask. Repeated answers were retained, including 142 normalized strings occurring across partitions. The study used 782,392 input and 233,691 output tokens plus the separate repair screen.

Collection was locked at d72268e and scoring at 57ff1bd. The [restart correction](../docs/pilot7.md) preserved serialized inputs. Both local fits produced identical decision archive hashes. [Private archive receipt](pilot7-archive.json). AI assistance covered implementation, analysis and writing. A separate AI reviewer checked the design, archive safeguards and numerical results including all recall curves and caps. This is internal verification. Prior studies remain intact, the sealed benchmark stayed closed and no paid or hosted generation was used.

## Decision

Keep conventional adaptive and centroid methods as controls. Test the next [controlled crossover](../docs/roadmap.md) before another optimization run. Prioritize transferable evidence from short answers and matched reference examples. The [485 additional public answer records](frontier-pilot7.md) remain quarantined. No frontier snapshot, model-wide accuracy, novelty or deployment readiness is established.
