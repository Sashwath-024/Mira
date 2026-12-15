# MIRA | Fifth milestone

15 December 2026 IST · Private development assessment · ₹0 / $0 · No final test access

**A second training instruction greatly improved recognition on that instruction and hurt the prespecified transfer endpoint.** At eight responses under an unseen system instruction, two neutral training draws identified **157/192 (81.8%)** deployments. Replacing the second draw with a terse instruction identified **150/192 (78.1%)**. The difference was −3.65 percentage points, paired 95% interval −5.74 to −1.56, exact two-sided sign-flip p=.015625. The most consequential finding was a complete loss of recall for Qwen2.5 0.5B under that shift. Do not deploy this as a general identifier.

[Measurement tables](pilot5-tables.md) · [Curves CSV](pilot5-curves.csv) · [Full metrics](pilot5.json) · [Completion remediation](pilot5-remediation.md) · [Design lock](../research/pilot5-protocol.md) · [Reproduction](../docs/pilot5.md) · [Literature and model access](../research/pilot5-literature.md)

![Eight-way recognition as evidence accumulates](pilot5-curves.svg)

## What changed

All eight historical quality failures passed a matched replay after switching to one larger generation allowance and replacing raw role concatenation with a native user turn where applicable. The replay retained 766/768 answers, versus 642/768 previously. The old plain wrapper remains unreliable. No repair answers trained the new engine.

The main study used eight pinned deployments, 48 unique filter-and-map compositions and eight response forms per composition. All source labels have identical tasks. Fitting used 16 panels, development four, calibration four and assessment 24. Different source processes were restarted for each assessment panel. This creates 192 source-panel decisions per main condition. The 24 panels are the units for uncertainty. This evaluates unseen compositions, not unseen task domains. The repeated primitives, prompts, common fitted parameters, shared hardware and one unseen instruction limit inference.

The [main audit](pilot5-quality.json) passed all model-condition thresholds with 9,448 usable answers out of 9,472 across 216 logical runtime groups. All 24 losses reached the 512-token ceiling. There were 4,096 distinct generation seeds due to deliberate matching across conditions. No identity matches required redaction. We observed 131 normalized strings across multiple panels. Identical short answers remain legitimate collisions. No episode at the primary endpoint lacked evidence. The new instruction had two incomplete slots in different episodes. Counting all episodes preserves equal support. Restricting post hoc to the 190 complete episodes gives 156/190 control and 149/190 augmented, still a seven-decision difference. The two exclusions would change class balance.

Both training conditions used 2,048 requested responses. Control had 2,046 usable with 242,920 input plus output tokens. Augmentation had 2,040 usable with 246,496 tokens. Same caps and counts do not ensure identical usable sample size or token spending. All evaluated methods receive the same held answers.

## Transfer and discrimination

| Eight-slot classifier | Neutral | Terse | Unseen |
|---|---:|---:|---:|
| Neutral repeats, character logistic | 96.4% | 62.0% | **81.8%** |
| Augmented character logistic | 92.7% | 85.4% | 78.1% |
| Augmented joint text and verifier | 91.1% | 85.9% | 79.7% |
| Behaviour only | 50.5% | 47.4% | 42.7% |
| Hard family first | 77.1% | 63.5% | 52.6% |
| Binary specialist reranking | 92.7% | 85.4% | 78.1% |
| Set attention | 90.1% | 89.1% | 78.1% |
| Set attention plus contrastive loss | 91.1% | 89.6% | 76.6% |
| Hybrid | 94.3% | 88.0% | 81.25% |

Control trained on neutral only. The other rows saw both neutral and terse. Terse rose from 119 to 164 correct with augmentation. Transfer to the unseen instruction lost 15 formerly correct decisions and gained eight. Seven panels lost one net decision each and 17 tied. Only seven nonzero panel contrasts drive the p-value. The study was sized as a screen for a 20-point change assuming panel SD .32 and two-sided paired t power around 83%. It was not designed to establish a small universal effect. The actual sign test enumerates all 2²⁴ assignments by exact counting, and the percentile interval resamples whole panels 10,000 times. Secondary comparisons, architectures, seeds and horizons are descriptive.

**Why the old specialist failed.** In the new condition the augmented detector triggered its Qwen500 versus Coder1500 specialist only four times. It corrected zero errors. With the true pair supplied, it could rank those two candidates correctly in 47/48 episodes. Full eight-way accuracy on those sources was only 19/48. The obstruction was the presence of other candidates. Of 24 Qwen500 episodes, 21 were called Coder500 and three were assigned to Liquid. Coder500 itself was correct on all 24. A fixed specialist for the previous study's hardest pair missed the new failure mode.

The [post hoc score decomposition](pilot5-margins.json) shows the augmented Qwen500 margin against Coder500 changing from +2.08 under neutral and +2.78 under terse to −4.19 on unseen. Unseen edge and arithmetic responses contributed −1.88 and −1.81 respectively. Code contributed only −0.05. Qwen500 used fences in 23/24 coding answers under every instruction. This points to instruction-sensitive non-code evidence. It cannot identify a training mechanism. The loss of five Qwen500 and six LFM700 decisions was partially offset by five gains for Granite and other source changes. Overall family accuracy by summing augmented probabilities reached 98.4% on unseen while exact accuracy reached 78.1%. A separately trained family-first gate discarded useful distinctions and scored just 52.6% exact.

### Additional environment controls

On four matched panels, the augmented classifier reached 28/32 under neutral, 28/32 at temperature .2, 25/32 with folded instructions and 21/32 under a simulated coordinator message. These figures do not establish invariance. Only temperature varied in the sampling control. The coordinator is a prompt envelope, without live tools or autonomous agents. Normalizing outputs only at inference reduced unseen accuracy to 52.6%. Training and evaluating on the same normalized representation recovered 74.0%. Retain raw answers for research and explicitly match preprocessing.

In the [Smol360 CPU comparison](../mira/pilot5/bridge.py), rounding linear weights to simulated eight-bit levels changed 12/32 outputs. All 32 rendered prompts matched the GGUF condition. FP32 and rounded answers differed from GGUF on 27 and 29 slots respectively. All three variants were attributed to Smol360 in all four episodes. This single-source check measures name-level recall only. Token sampling, implementation, conversion and arithmetic differ across frameworks. An identification system intended to distinguish precision variants would need separate labels and different evaluation.

## Accuracy, calibration and rejection

| Unseen instruction | 1 | 2 | 4 | 8 | 16 | 24 | 32 | 64 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Neutral repeats | 42.7 | 53.6 | 66.1 | 81.8 | 82.3 | 85.9 | 85.4 | 87.5 |
| Augmented | 46.9 | 48.4 | 67.2 | 78.1 | 83.3 | 85.9 | 87.5 | 87.5 |
| Attention | 44.3 | 50.5 | 65.6 | 78.1 | 87.5 | 87.5 | 91.7 | 87.5 |
| Independent groups | 24 | 24 | 24 | 24 | 12 | 8 | 6 | 3 |

Percent exact at full coverage. Disjoint groups at each budget share evidence across budgets. At 32 slots both attention variants reached 44/48. At 64 the augmented model scored 21/24 by identifying all seven other models and missing Qwen500 every time. The control also missed all three Qwen500 episodes at 64. Apparent perfect scores in some seen environments involve three groups. These results support testing attention at longer budgets and show that pooling can reinforce a systematic error. No architecture is promoted.

At a .90 cutoff on unseen, augmented accuracy was 101/112 (90.2%) with 58.3% coverage. Ten of the eleven accepted mistakes came from Qwen500. No Qwen1500 episode was accepted. The control achieved 94/106 (88.7%) at 55.2% coverage. The hybrid achieved 139/155 (89.7%) at 80.7%. The augmented sequential rule accepted 103/192 by eight, 91 correct, averaging 6.75 slots. It saved calls without improving accepted accuracy relative to thresholding at eight. Prioritize full evidence.

Calibration used only four compositions across two instructions. For attention on unseen, temperature scaling from the known conditions worsened NLL from .655 to .940 and five-bin ECE from .044 to .151. For the hybrid NLL worsened from .670 to 1.040. The augmented linear method selected temperature 1. Its ECE was .064. Confidence is not an error guarantee.

### Previously unseen targets

The official Qwen2.5-Coder 7B Q4_K_M checkpoint completed [384/384 answers](pilot5-unknown-quality.json) under neutral and unseen instructions. It was excluded from all fitting, calibration and tuning. At eight unseen slots the augmented model rejected 24/24 at .90 with AUROC .884. On known deployments it accepted 112/192, of which 101 were correct. Under neutral it falsely accepted 1/24, AUROC .868, with known accuracy 126/126 at 65.6% coverage. A zero count in 24 episodes has an approximate one-sided exact 95% upper bound of 11.7% under independent trials. Only one unknown checkpoint was sampled. Forced eight-way predictions on its unseen answers included ten Coder1500 and eight Qwen1500 decisions. This is a rejection experiment. There is no trained 7B class or claim of exact 7B identification.

For a separate leave-family-out test, all Liquid examples were withheld from a six-model refit and calibration. On unseen instructions, 19/48 Liquid episodes were falsely accepted (39.6%, AUROC .571). Known coverage was 76/144, with 63/76 correct. Maximum probability is unsafe as a universal unknown detector. Unknown-family and sibling tests must both pass before deployment.

## Bounded optimization and validity

The [search ledger](pilot5-search.json) records 25 development comparisons. The only variable was joint verifier weight in the augmented classifier. All five panel draws retained full source and condition blocks. The mean full-coverage exact scores at weights 0, .25, .50, .75 and 1 were 91.875%, 91.25%, 90.9375%, 90.3125% and 89.6875%. None improved mean accuracy. The gate kept zero verifier weight. Search took 9.81 CPU seconds within a two-hour cap. No adaptive probes, differential promotion, further tuning or access to the sealed test. Pilot 5 retains prior negative findings and did not retest either earlier hypothesis.

The main run processed 1,158,678 native input plus output tokens over about 54 minutes between first and last answer timestamps, including restarts and pauses. The separate 7B run used 34,745 tokens over about seven minutes and 24 additional runtime sessions. The Transformers bridge cost about 401 seconds of elapsed batch generation. Including the 768 repair calls and 64 bridge calls gives **10,688 generated slots** in this milestone. The local fits took 26.1 and 27.2 seconds. Times overlap and should not be added as total elapsed time. Per-request latency sums include concurrency. No external compute charges. Intermittent Vulkan device enumeration failures were retried before any affected process generated answers. The verified 7B download recovered from transient DNS failures. No raw outputs were committed.

Both fits matched all six network checkpoints, decision arrays and reported scores. The unknown replays also matched. Independent review reproduced the primary counts, sign test, uncertainty, coverage and search results. A separate refit reconstructed the held-family metrics. This verifies repeat computation on fixed data only. The private archive data/MIRA-DB-pilot5-v1-a371f932be56.zip has SHA-256 457e27eb9dcff851a6eab61478f2d0d500d483670b2350d9db8c81d1a1753d58. Codex assisted in study design, implementation, generation, statistical analysis and writing. Human authors should independently check the work before any submission.

## Research judgment

The strongest supported claim is conditional. Matching a second instruction can help markedly under that instruction while worsening transfer to another. The hardest pair can move across environments. New similarity learning and hierarchical routing did not demonstrate a reliable universal advantage. The [literature comparison](../research/pilot5-literature.md) documents substantial prior work on fine-grained identification, runtime effects and sequential tests. A credible next contribution requires cross-family and cross-runtime replication, stronger public baselines and risk control on unknown deployments.

Keep the neutral logistic model as an accuracy reference and the attention model as a long-budget challenger. The next study should cross several genuinely independent instruction families with matched checkpoints, explicitly hold out a deployment stack, and constrain worst-source recall and false acceptance before optimizing average accuracy. See the [roadmap](../docs/roadmap.md).
