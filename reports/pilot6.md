# MIRA | Sixth milestone decision

16–17 December 2026 IST · Ten verified known deployments · Two held-out model lines · Private research · ₹0 / $0 service expenditure

**Do not promote the self-correcting policy.** It improved Qwen2.5 0.5B recall from 24/40 to 29/40 on a new system instruction. Six episodes improved and one regressed. The 12.5 percentage point difference was inconclusive (paired 95% interval 0 to 25 points, exact two-sided McNemar p=.125). On the original failure instruction, both policies identified only 2/8 Qwen500 episodes correctly. The proposed correction also damaged two other sources and rejected too few unknowns.

The most promising lead is choosing better questions with simple scoring. The largest deployment risk is assigning a new model to a known class with very high confidence. The quality screen failed on Danube. All comparisons remain diagnostic. No search, model promotion, publication or sealed evaluation occurred.

[Design lock](../research/pilot6-protocol.md) · [All comparisons](pilot6-tables.md) · [CSV](pilot6-curves.csv) · [Full metrics](pilot6.json) · [Source audit](pilot6-quality.json) · [Reproduction](../docs/pilot6.md) · [Prior work](../research/pilot6-literature.md) · [Separate frontier intake](frontier-intake.md)

![Paired recall by model under the held system](pilot6-recall.svg)

## What failed in Pilot 5

We reconstructed the frozen Pilot 5 character decisions from the original source data and compared each result with saved logits. [Retrospective measurements](pilot6-retrospective.json) · [Score decomposition](pilot5-margins.json).

* Under the augmented model, the average Qwen500 advantage over Coder500 was +2.08 under neutral, +2.78 under terse and **−4.19 under the new instruction**. All 24 new-instruction panels favored Coder500 over Qwen500. For the neutral-only model the corresponding new-instruction mean was −2.77, with 19/24 negative. The failure was present with both training distributions.
* Edge cases and arithmetic contributed −1.88 and −1.81 respectively. Code contributed only −.05. Coding fences remained present in 23/24 Qwen500 answers in each condition. The learned character signal changed direction on non-code responses. Input style, task conventions and behaviour are entangled. There is no causal evidence that the weights themselves or coding ability changed.
* In the failed condition the variance of the summed eight margins was 1.078 times the sum of their individual variances. This measures net covariance within a panel on one comparison. It cannot prove independence or estimate every cross-task dependence. The primary problem was a consistently negative mean. Combining eight such panels reproduces the failure at 64 responses even if covariance is small.
* Dividing aggregate scores by four removed all ten incorrect Qwen500 calls above .90 confidence and recovered zero labels. Positive temperature scaling preserves rank. Calibration can temper confidence but cannot repair systematic ranking errors.

This motivated a challenger that revisits the evidence, contrasts the leading hypothesis against alternatives and downweights correlated or unstable probes. Only fresh Pilot 6 evidence trained the new models.

## Design and evidence quality

The original eight targets were retained and joined by both general and coding-specialized Qwen2.5 7B Instruct artifacts. Coder7B joined as a known class on fresh data. The Pilot 5 unknown result is unchanged. TinyLlama 1.1B Chat and H2O Danube3 500M Chat were withheld completely from fitting, selection, calibration and threshold setting. They are two distinct held-out model lines, with no guarantee of independent ancestry.

We generated 72 settings with ten diagnostic tasks each. Sixteen panels trained the models. Eight separately estimated probe reliability and utility. Eight calibrated the scores. Forty held panels received a system instruction excluded from those stages. We also replayed matched instruction, template, temperature and language-task conditions on subsets. The project verified 760 distinct prompt texts and disjoint runtime groups across roles. Prompt forms and operations recur. A switch to language tasks on four panels cannot establish full domain generalization.

| Collection | Valid / scheduled | Interpretation |
|---|---:|---|
| Ten known models | 13,160 / 13,200 | Both 7B targets completed 1,320/1,320 each |
| TinyLlama | 388 / 400 | 97% |
| Danube | 376 / 400 | **94%, below 95%** |
| Separate runtime comparison | 159 / 160 | One incomplete native Transformers slot |

The main grid contains 14,000 slots across 510 runtime sessions, 8,000 matched seeds, 916,478 input and 345,190 generated tokens. All 76 losses hit the cap. Of Danube's 24 failures, nine involved code, nine list repair and four JSON. Among known targets 25 of 40 failures involved instruction priority. We retained empty or incomplete positions with zero evidence. We masked six responses matching identity patterns. We observed 208 normalized strings across multiple panels. Repetition is expected for short labels. Source, seed, template, latency, cost and termination fields were excluded from the feature text.

The [complete-panel sensitivity check](pilot6-sensitivity.json) kept 35 blind panels where all ten probes succeeded across all ten known models. Full-sample exact scores of 76.75% and 78% became 76.0% and 76.29%. Qwen500 had all 40 panels complete. Limiting analysis to the 35 common panels changed its paired counts to 19/35 and 24/35. This selective subset is unavailable to a deployed detector. It does not replace the locked endpoint.

## What the challenger changed

The first four prompts are identical. For each remaining step the [policy](../mira/pilot6/policy.py) considers which diagnostic separates the current leader from plausible alternatives under both development conditions. It discounts correlation with previously used questions. On every answer it recalculates midpoint-adjusted, clipped and reliability-weighted margins from all evidence. Holding some probability mass for alternatives allows a discarded hypothesis to return. Benchmark orders use the same answer cache, identical eight-slot allowance and 512-token output cap. Actual costs differ. This is a replay of fresh-context probes rather than a live conversational test.

| Method at eight responses | Exact / 400 | Qwen500 / 40 | Lowest source recall |
|---|---:|---:|---:|
| Fixed character logistic | 307 | 24 | 57.5% |
| Fixed, reconsidered scores | 299 | 23 | 55% |
| Challenge order, simple scores | 317 | 28 | 60% |
| Full challenger | 312 | 29 | 62.5% |
| Global utility order | 316 | 26 | 62.5% |
| Conventional adaptive | 319 | 27 | 60% |
| Frozen BGE | 260 | 15 | 22.5% |
| Set attention | 271 | 12 | 30% |
| Reliability-aware attention | 273 | 12 | 30% |
| Hard-negative contrastive attention | 269 | 12 | 30% |
| Statistical-neural hybrid | 310 | 17 | 42.5% |
| Hybrid on challenge order | 319 | 23 | 57.5% |

**The extra weighting was costly.** Given identical challenge-selected answers, reconsideration repaired 13 errors and damaged 18 previously correct decisions. The complete method gained 30 and lost 25 against fixed, a net five cases or +1.25 points (exploratory paired interval −2.0 to +4.75). Qwen500 precision rose from 24/30 to 29/33. Its swaps to Coder500 fell from ten to five, while confusions with Coder1500 rose from three to five. Coder500 and LFM700 each lost 3/40 (7.5 points), breaching the five-point regression limit. The worst model, Qwen1500, improved from 23/40 to 25/40. Hidden regressions would be missed by looking only at the minimum.

For the **matched 7B pair**, fixed reached 63/80 and challenge 62/80 in ten-way classification. Each made eleven direct general–Coder swaps. With true pair membership supplied, fixed reached 68/80 and challenge 65/80. Challenge order with simple scoring achieved 68/80 against all ten labels and seven direct swaps. These are secondary comparisons. They offer a reason to investigate diagnostic choice separately from score correction.

## How much evidence is enough?

| Blind instruction, exact % | 4 | 8 | 16 | 32 | 64 |
|---|---:|---:|---:|---:|---:|
| Fixed | 59.0 | 76.75 | 90.5 | 92 | 100 |
| Challenger | 59.5 | 78 | 92.5 | 94 | 100 |
| Conventional adaptive | 59 | 79.75 | 94 | 94 | 100 |
| Attention | 51.5 | 67.75 | 82.5 | 92 | 96 |
| Hybrid on challenge order | 59.75 | 79.75 | 90 | 97 | 100 |
| Independent panel groups | 40 | 40 | 20 | 10 | 5 |

The 64-slot result represents only 50 decisions sharing five groups. It has no claim to perfect generalization. The 32-slot hybrid score is 97/100 against ten local targets with ten groups. It was selected for discussion among many descriptive comparisons. It does not establish an improvement over Pilot 5, which used different models, tasks and environments. At eight slots the challenger averaged 731 tokens versus 724 fixed. Its 64-slot budget averaged 5,850 tokens. Longer decisions average disjoint eight-answer score blocks. Candidate selection restarts in each panel.

### Shift and framework sensitivity

On the same eight panels, the challenger scored 82.5% neutral versus 75% on the earlier failure instruction. Fixed declined from 85% to 68.75%. On the four auxiliary panels, challenger accuracy changed from 80% to 67.5% with folded role framing, 85% at lower temperature and **47.5% on language tasks**. Fixed changed from 82.5% to 57.5%, 90% and 45% respectively. The worst measured environment therefore remained below chance-adjusted deployment goals. Different subset sizes prevent interpreting an across-condition minimum as a universal lower bound.

For the Smol360 CPU bridge, llama.cpp and Transformers received identical token IDs, greedy decoding and the same GGUF artifact, dequantized in Transformers. Ten of 40 answer texts differed. Native saved weights and simulated eight-bit rounding in Transformers differed on 7/39 jointly valid answers. Native versus GGUF reconstruction differed on 21/39. The fixed classifier identified Smol360 on 4/4 panels in every condition. Kernel arithmetic, decoding and the reconstruction pathway can contribute to disagreement. This measures only single-source recall. It cannot establish invariance across all models or precision levels.

## Confidence and previously unseen models

At the .90 threshold on known episodes, the challenger made two errors among 110 accepted decisions (98.2% accuracy at 27.5% coverage). Fixed made seven errors among 187 (96.3% at 46.75%). The 19.25-point coverage difference fails the comparison guard. The challenger's ECE rose from the fixed .050 to .074 despite slightly better NLL. Requiring the same leader at four and eight slots yielded 100/101 correct with 25.25% coverage. Requiring branch agreement and no leave-one-probe reversals accepted 99, still with one error. It discarded two correct decisions. These results do not support deploying the veto.

| Eight-slot rule | Known selective accuracy | Coverage | Known false rejection | TinyLlama false acceptance | Danube false acceptance |
|---|---:|---:|---:|---:|---:|
| Fixed confidence | 96.3% | 46.75% | 53.25% | 97.5% | 97.5% |
| Challenger confidence | 98.2% | 27.5% | 72.5% | 82.5% | 52.5% |
| Challenger distance | 75.6% | 87% | 13% | 72.5% | 40% |
| Challenger energy | 86.0% | 82.25% | 17.75% | 100% | 97.5% |
| Challenger conformal singleton | 74.1% | 29% | 71% | 65% | 62.5% |

**A specific failure deserves priority.** Forced fixed predictions assigned 39/40 episodes from each unknown to LFM350. Mean maximum probabilities were .993 and .993. Even after restricting to complete ten-answer pools, fixed falsely accepted 30/30 TinyLlama and 21/21 Danube. Censoring cannot by itself account for this failure. Under the challenger, 39/40 TinyLlama and 35/40 Danube were still assigned to LFM350 when forced. The output space can map unfamiliar behaviour into one familiar class very confidently.

Fixed distance ranked unfamiliar examples better than confidence (AUROCs .903 and .892) while its threshold learned only from known environments accepted 39 and 32 unknowns. Ranking and threshold transfer are separate issues. Energy was particularly poor under the declared direction. We did not invert it after observing results. The conformal calculation used only eight base calibration panels per class. Exchangeability across unseen systems and new labels cannot be assumed. Both unknowns are now exposed and must be retired from future blind confirmation.

## Decision, validity and next step

The experiment was powered as a large-effect screen. At assumed .40 discordance, power for +30 points was 86.3%, falling to 44% for +20. Only seven panel pairs disagreed on the actual primary endpoint. We used the locked exact paired test and 10,000 panel bootstrap draws. Shared task skeletons and versions, correlated environments, one blind instruction and collection in separate availability windows all limit inference. Known and unknown families were collected at different times. No time or deployment metadata entered scoring. No secondary p-values are used to select a model.

**Keep fixed sparse scoring as the reference. Replace the current correction rule.** Test probe selection with raw scores against global and conventional adaptive orders at matched token cost, using independent new instruction and language domains. Treat cross-environment distance calibration and the LFM350 false-acceptance concentration as the next scientific problem. Keep the earlier negative adaptive and differential findings. Existing work covers active identification, sequential probing and runtime fingerprints. This study establishes no novelty.

Both fits matched six neural checkpoints, the linear model artifact, decision arrays, all scores and primary statistics. Reproduction used the same data and a cached frozen encoder. First run p6-1797449434883419700, repeat p6-1797449570306837000. Independent code and statistical review verified the primary, regressions, coverage and open-set energy and confidence results. Three interrupted weight transfers were recovered from verified ranges. The prelaunch Vulkan identity check retried when needed. No output was replaced for correctness. Raw records and weights remain private. Archive data/MIRA-DB-pilot6-v1-47ca6f0d524c.zip, SHA-256 7e30b079903c8451f48e6051bdb7eca4a86f0fac9cca086fa09d50f3f3eaee81.

Codex assisted with design, implementation, local collection, analysis and reporting. Independent agent review is distinct from external scientific replication or human peer review. Check the study against institutional requirements before submission.
