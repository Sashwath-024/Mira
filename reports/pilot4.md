# MIRA | Fourth experimental milestone

14–15 December 2026 IST · Eight verified deployments · Private development data · ₹0 / $0 service expenditure

**Pooling responses works in this controlled setting. The adaptive policy missed its primary objective.** The prespecified character and format fusion identified **109/128** source-panel episodes at 32 response slots. The highest observed architecture, a three-component ensemble, reached **111/128 (86.7%, panel interval 82.0–91.4%)**. Those two extra correct decisions do not establish superiority. The most consequential failure was transfer to a different system instruction. Keep a simple fixed questionnaire as the reference, verify prompt robustness and investigate cross-size confusions before optimizing.

[Measurement tables](pilot4-tables.md) · [CSV](pilot4-curves.csv) · [Full metrics](pilot4.json) · [Lock](../research/pilot4-protocol.md) · [Reproduction and methods](../docs/pilot4.md) · [Literature](../research/pilot4-literature.md) · [Catalogue](../catalogue/pilot4.json)

![Fusion accuracy with all eight labels, overall and on small Qwen episodes](pilot4-curves.svg)

## Design and evidence quality

All five Pilot 3 deployments were retained. Added Qwen2.5 and Qwen2.5-Coder 1.5B plus Granite 3.3 2B. Each artifact was SHA-256 verified. These are exact local Q4_K_M configurations from four families. Family, base checkpoint, tokenizer, size and instruction tuning can covary. The experiment cannot attribute effects to training or identify arbitrary hosted services, versions or reasoning effort.

The [generator](../mira/pilot4/tasks.py) produced 128 base prompts across 16 panels with zero exact base-prompt overlap with Pilot 3 after case folding and trimming. The eight categories recur, with distinct underlying problems, equivalent forms, edge cases, priority conflicts and second draws. These are unseen roots within familiar families. Each of the 128 episodes uses its own 32 responses. Different deployments share the tasks in a panel. Question order is replayed offline from independent contexts except that review incorporates the actual prior answer. No live conversation beyond those pairs was tested.

Each outer rotation used eight panels to train, two to estimate diagnostic usefulness, two for calibration and four for evaluation. All variants and environments of a root stay together. We average the 20 random orders within a panel. The 16 panels are the resampling units. Training sets overlap and deployments recur, so uncertainty is conditional on this catalogue. The prespecified screen could detect roughly 12.4 points with independent decisions or 17.7 points under the assumed clustering. It cannot settle a five-point gain. All intervals are paired where comparing methods, using 10,000 panel bootstrap draws. Two-sided sign flips enumerate 65,536 assignments and assume exchangeable signs. Only the two locked tests received Holm correction.

[Collection audit](pilot4-quality.json) · 5,440 scheduled answers and 5,650 physical attempts. Of 210 retries, 34 recovered, 95 hit the larger cap and 81 ended with a divergent prefix. Both attempts were charged to the budget. No metadata or generated code execution entered the classifier. No explicit identity redactions fired. A total of 102 distinct answer strings recurred across panels, expected for short numbers, choices and repeated output conventions. This is a root split, with no claim of unseen vocabulary.

| Condition | Usable / slots | Attempts | Input + output tokens |
|---|---:|---:|---:|
| Native Vulkan | 4,024 / 4,096 | 4,201 | 367,877 |
| Changed system instruction | 1,020 / 1,024 | 1,028 | 84,944 |
| Common plain template | 156 / 256 | 357 | 75,833 |
| Native CPU | 64 / 64 | 64 | 4,602 |

**Quality gate failed.** LFM350 native completed 486/512 (94.92%) and seven of eight plain-template strata missed 95%. Difficulty probes account for 47 of 72 lost native answers. Excluding failed blocks could select easier tasks. We retained all episodes, assigned invalid answers zero evidence, and omitted invalid training rows. A descriptive common-support replay kept 457/512 slots per deployment, removing an incomplete slot for every deployment. Fusion fell from 85.2% to 80.5% and format moved from 73.4% to 74.2%. That selection changes task mix and evidence quantity. No bounded optimization trial, autonomous search, paid operation, cloud inference or sealed evaluation ran.

## Candidate-specific selection

The [policy](../mira/pilot4/route.py) starts uniform. On development panels it estimates both directions of every class-pair margin per category and shrinks noisy values toward the pair mean. At every completed pair it weights each remaining contrast by the product of its two current probabilities. It discounts a second use and disallows a third. Fixed uses identical utilities with uniform weights. This is a surrogate for discrimination, with no optimality or likelihood guarantee. Calibration uses a separate temperature per budget and policy. We kept the original locked equal average of raw and masked character scores throughout routing.

| Scheduled responses | Random | Fixed | Targeted |
|---:|---:|---:|---:|
| 1 | 25.7% | 32.8% | 32.8% |
| 2 | 30.6% | 35.2% | 35.2% |
| 4 | 40.5% | 43.0% | 47.7% |
| 8 | 52.7% | 65.6% | 62.5% |
| 16 | 68.4% | 78.9% | 78.9% |
| 24 | 77.3% | 77.3% | 84.4% |
| 32 | 85.2% | 85.2% | 85.2% |

Chance is 12.5%. At eight slots, targeted gained seven correct decisions and lost eleven against fixed. **80/128 versus 84/128**, difference −3.1 points (95% interval −10.2 to +3.9, raw p=.547, adjusted p=.906). For the original Qwen pair, **16/32 versus 19/32**, difference −9.4 points (−25.0 to +6.3, raw p=.453, adjusted p=.906). This provides no evidence for the prespecified material gain. Uncertainty also precludes a universal conclusion against adaptation.

At 24 slots, targeted reached 108/128 versus 99/128 fixed, +7.0 points (3.1 to 11.7, unadjusted p=.0156). This is a post hoc contrast among many budgets and methods. It needs independent replication. Random still improved 7.8 points from 24 to 32 (4.8 to 10.9), while targeted added one net correct decision. The endpoint equality is required by the shared pool. No universal plateau is established. No independent probes were reserved beyond 32. A future study should compare 24, 32 and 48 using fresh roots.

### Cost and abstention

Eight scheduled slots cost an average of 730, 751 and 777 tokens for random, fixed and targeted respectively. The corresponding physical attempts were 8.22, 8.34 and 8.33. At 32 slots, mean expenditure was 2,874 native tokens, 32.82 attempts and 31.44 valid responses. Native tokenizer counts are imperfect measures of compute.

The prespecified hard caps reserved 3,200 tokens before each pair. Actual mean spending stayed well below each cap. At caps 3,600 / 4,000 / 4,800, random obtained 47.7 / 60.5 / 73.3%, fixed 60.2 / 64.1 / 76.6%, targeted 57.0 / 68.8 / 79.7%. An additional eight-physical-attempt cap reserving one possible retry per next slot gave 50.3 / 57.8 / 60.2% respectively. This can stop after A. The ordering depends on the cost definition. See [supplementary checks](pilot4-followup.json).

The targeted rule accepted 69 episodes and got 66 right, **95.7% selective accuracy at 53.9% coverage**, with 59 abstentions. Only 1/16 Coder1500 versus 15/16 Smol360 episodes were accepted. Mean cost was 23.25 slots, 23.84 attempts and 2,043 tokens. Fixed reached 90.1% at 63.3% coverage and random 97.4% at 45.1%. The selective figures describe different subsets. The threshold is unsuitable for deployment without coverage and risk controls. At 32, fusion temperature scaling worsened NLL from .465 to .480, Brier from .220 to .233 and five-bin ECE from .022 to .063. Sixteen calibration episodes per fold are too few to assume reliable confidence. Unknown models were never tested.

## Within-family identification

At 32, fusion got 25/32 small Qwen, 22/32 larger Qwen and 31/32 LFM episodes correct against all eight labels. Restricting the same scores to the known pair yields 31/32, 27/32 and 32/32. Supplying pair membership makes the problem substantially easier. Filtering predictions to the five original classes likewise yields 78/80 among those sources. That is an eight-way fit with privileged candidate restriction, separate from the Pilot 3 five-class experiment.

**Nine of 19 errors were Qwen500 versus Coder1500** (six in one direction, three in reverse). Only one was a small same-size sibling swap. At eight slots the cross-size pair occupied the top two targeted positions in 35/128 episodes. It became the leading problem only after looking at held outcomes. Development margins favored code for this pair in three rotations and review in one. The original small pair favored edge cases in three rotations. The larger Qwen pair split between difficulty and edge cases. At eight slots targeted also trailed fixed for larger Qwen (34.4 vs 40.6%) and LFM (68.8 vs 71.9%). This tests additional known pairs, with no evidence yet of transfer to previously unseen model pairs.

Across all targets, edge cases produced 37.5% exact accuracy for a single A+B pair, structured output 35.2% and algorithm selection 24.2%. Omitting structured questions cost fusion 14.8 points at the endpoint. Four answers were removed, so the change conflates category and quantity. The self-review category produced 10 repairs and 17 regressions on 250 valid pairs under the joint key-and-format rule. A changed format can account for a transition. Python results describe static coding patterns only.

## Formatting investigation

[Reanalysis of Pilot 3](pilot4-retrospect.json) reproduced the original confusion matrix. The word mask got 43/50 versus 41/50 for the original combined classifier, +4 points (−10 to +16, exploratory p=.781). Trimming or collapsing whitespace still gave 43/50. Removing fences gave 42/50. Masking visible characters after word replacement gave 38/50. Punctuation alone scored 32/50 and normalized words 30/50. Omitting the output-format pair at inference lowered the word mask to 37/50. The feature retains counts, boundaries and grammar. It is not a pure measurement of visual typography.

In Pilot 4 the mask reached 73.4%, collapsed 72.7%, punctuation 62.5%, normalized words 74.2% and raw character features 85.2%. The exploratory raw-minus-mask difference was +11.7 points (3.9 to 21.1, unadjusted p=.025). The label space, problems, paired versus single-response training, and number of slots changed from Pilot 3. These results do not isolate the effect of adding three models.

| Change to native A1 | Jointly valid slots | Mask top-1, native → changed | Format changed |
|---|---:|---:|---:|
| Second draw, different seed | 993/1,024 | 53.1 → 51.6% | 39.6% |
| System instruction, same seed | 1,001/1,024 | 56.3 → 21.9% | 42.0% |
| Plain template, same seed | 154/256 | 34.4 → 21.9% | 100% |
| CPU, same seed | 64/64 | 62.5 → 50.0% | 21.9% |

These are matched available first-arm answers out of eight per episode. No matched episode was empty. The instruction shift reduced masked accuracy in all 16 panels, −34.4 points (−43.8 to −26.6, exploratory p<.001). Normalized accuracy also fell from 54.7% to 13.3% and fusion from 61.7% to 23.4%. A similar fraction of changed masks on ordinary repeats did much less harm. Direction of the changes matters.

Seven deployments received exactly the same rendered native first prompts. Granite used a distinct wrapper. This rules out visible template differences as a complete explanation, but tokenization and runtime effects remain. Only one of 32 plain tasks completed in both conditions for all eight models. Unmatched full-slot mask accuracy changed from 46.9 to 21.9% there. Template effects and censoring cannot be cleanly separated. CPU covered one panel under the same llama.cpp build. Batch order, backend arithmetic and sampling can interact. No second framework, independent day replication or independent full deployment session was tested. Formatting is useful in a matched environment and fragile under instruction drift.

## Architecture decision and next study

At 32 the length baseline reached 37.5%, behaviour 69.5%, frozen MiniLM 65.6%, scratch byte CNN 72.7% and extra hashed-character MLP 77.3%. Raw logistic, joint logistic and designated fusion tied at 85.2%. The ensemble averaged fusion, joint and encoder scores. Its +1.6 points over fusion had a paired interval of −3.1 to +6.3 and unadjusted p=.766. At eight random slots the ensemble reached 60.3% versus joint 58.9%. The split does not justify committing to a neural architecture. Replicate the fixed sparse joint model and the ensemble as challengers. Preserve the primary fusion for comparison.

The next question is whether probe value survives changes in instructions and unseen task families. Cross the same weights with two supported frameworks, randomized collection sessions, uniform stopping semantics and a held-out system instruction. Add a predeclared cross-size Qwen stratum and unrelated stronger checkpoints. Compare repeat draws with additional distinct problems. Collect fresh calibration panels and measure source-level risk and coverage. Keep transition features secondary. [Prior work](../research/pilot4-literature.md) already addresses sequential identification and surface cues. No novelty claim is supported.

## Reproducibility

Internal lock 25717ec. First fit p4-1797273117265719500, repeat p4-1797273167106714600 at 7d4db25. Both used the same fixed data and cached encoder. All 26 hashed training artifacts and the replay outputs matched. Independent review verified 21 fusion grids, the two contrasts, swaps and selective accounting. Retraining verifies software reproducibility only. The private archive is data/MIRA-DB-pilot4-v1-e00b2999a157.zip, SHA-256 ac9ddb62bfdccfd4d617a2b21ef19edb427d44886600f0885823948510cd6e5c. Partial transfers were recovered through verified ranges. No raw answer or weight was committed. Codex assisted with design, collection, analysis and writing. Human authors should independently verify all claims before submission.
