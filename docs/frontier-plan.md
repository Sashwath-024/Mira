# MIRA | Frontier identification plan

16 December 2026 · Proposed development strategy · ₹0 authorized spending · The [Pilot 6 lock](../research/pilot6-protocol.md) stays unchanged

**Goal. Identify the exact model behind anonymous responses across a continuously updated set of frontier systems.** Measure how often MIRA is right, where it fails, which targets are supported and when the available evidence cannot distinguish candidates. A reliable detector must be allowed to report a shortlist, family, conflicting evidence or insufficient evidence.

The first two workstreams run in parallel. Finish the controlled error investigation and obtain legitimate, independently verified frontier labels. Waiting until the small-model pipeline is perfected before testing frontier systems would risk optimizing the wrong problem.

[Target review queue](../catalogue/frontier-review-2026-12-16.csv) · [Pilot 5 scorecard](../reports/pilot5-robustness-floor.csv) · [Pilot 5 study](../reports/pilot5.md) · [Research register](../research/literature.md) · [Original roadmap](roadmap.md)

## 1. Define a claim we can defend

Maintain a dated universe of publicly documented, released general-purpose, reasoning and coding models that can respond in text or code. Include leading commercial and open-weight families and their active predecessor versions. Record private, preview, discontinued, unverified, inaccessible and non-text offerings in separate lists. For each sweep, enumerate provider catalogs and official model cards first, then reconcile historical lists and third-party leads. An absent provider stays visible as an inventory gap. Do not silently drop an inaccessible competitor. Publish the snapshot date, inclusion rule, denominator, additions, retirements and exclusions with every score.

**What counts as a label**

| Level | Minimum evidence | Maximum claim |
|---|---|---|
| Pinned weights | Revision, tokenizer, file hashes, quantization, template and runtime record | Tested artifact or checkpoint, according to which changes were crossed |
| Verified hosted snapshot | Provider-confirmed version, endpoint, request record, observed configuration and date | That snapshot within the tested access conditions |
| Moving alias or fixed product without version evidence | Official ID and dated collection window with route stability checks | Dated deployment only |
| Unverified router, model self-report, composite agent | No independent attribution chain | Unlabelled challenge input, never supervised ground truth |

Separate family, exact checkpoint, serving configuration, reasoning mode and application wrapper. Keep effort as an auxiliary label only where externally set and verified. For two aliases that yield the same underlying model and response distribution, output-only attribution cannot distinguish which name was used. A chatbot that switches models may have no single correct source. Detect source changes, report segments or abstain. Never use a vendor name extracted from boilerplate as proof.

Release four distinct benchmarks. Active identification allows matched diagnostic questions in fresh sessions. Passive text and passive code receive no new queries, with original prompts optional and reported separately. Project and agent attribution groups all files, generated steps and tool outputs by project, reporting mixed or edited provenance. A good active score establishes no passive capability. Begin with active because it offers the strongest control over evidence, while collecting legitimate passive examples independently.

## 2. Why change direction now

An equal-weight reanalysis of [Pilot 5](../reports/pilot5-robustness-floor.csv) exposes the risk. Each cell is one deployment under one instruction. Repeated conditions share panels. These are descriptive retrospective scores.

| Detector | 8-slot mean | 8-slot worst cell | 32-slot mean | 32-slot worst cell |
|---|---:|---:|---:|---:|
| Character logistic, neutral training | 80.03% | 16.67% | 83.33% | 0% |
| Character logistic, instruction augmentation | 85.42% | 0% | 93.06% | 0% |
| Set attention | 85.76% | 29.17% | 97.22% | 33.33% |
| Contrastive attention | 85.76% | 20.83% | 97.22% | 33.33% |
| Hybrid | 87.85% | 8.33% | 95.14% | 0% |

There were 24 decisions per cell at eight slots, six at 32 and three at 64. At 64 all six tracked methods had at least one zero-recall cell. High averages can coexist with systematic failure. Preserve set attention as the main neural challenger. Keep sparse logistic and simple pooling as permanent controls. A larger neural network has to improve these outcomes on fresh data.

## 3. Phase order and decision gates

| Phase | Work | Evidence required to advance |
|---|---|---|
| 0 · Baseline and scope | Preserve all previous pilots, split the product into the four benchmarks and track aliases and rights. | Reproducible baseline, dated inventory and explicit unsupported list. Review queue and retrospective scorecard now exist. |
| 1A · Finish Pilot 6 | Complete and verify downloads. Run the locked ten-way study with the matched general and Coder 7B pair, TinyLlama and Danube as unknowns. Implement the locked policy before looking at assessment scores. | Follow the original stop and promotion criteria exactly. A negative result closes the hypothesis. It does not halt the frontier data track. |
| 1B · Frontier access, concurrent with 1A | Resolve the six historical free leads and the first-party weight leads. Confirm terms, model identity and a zero-spend boundary. Run a small balanced eligibility check only for authorized targets. | A model joins supervised work only when identity, matched prompts, automation, retention and model-training permissions are documented. Unavailable targets remain explicit. |
| 2 · Frontier feasibility | Recruit a first cohort of at least 12 distinct snapshots across at least four families, with multiple close pairs and at least two substantial open-weight families. Add at least two hosted families when permitted. | Reproduce labels and controls on fresh sessions. Separate closed and open evidence. Call an open-only result an open-weight result. Keep expanding in cohorts, benchmarking the whole admitted catalog after each addition. |
| 3 · Build the detector | Establish passive and active baselines, a learned response-set encoder, an independent behaviour head and a verification mechanism. Run the fixed ablation ladder below. | Replicate gains on held domains, instructions and dates. Reject gains caused by provider markers, prompt imbalance or low coverage. |
| 4 · Open world and uncertainty | Reserve unseen siblings, new families, later releases, mixtures, edits, unsupported languages and insufficient evidence. Fit risk thresholds on separate validation groups. | At fixed known coverage, improve unknown false acceptance and worst-source errors. No promotion if the detector solves uncertainty by refusing a difficult known class. |
| 5 · Independent confirmation | Size a new collection from development variance. Freeze detector, label set, thresholds, costs and analysis. Custodian runs one evaluation on untouched groups, then a separately collected time-shift replication. | Independent review confirms provenance, uncertainty, controls and failure cases. If it fails, retire exposed data to development and obtain a fresh confirmation set. |
| 6 · Rolling operation | Version the reference bank and supported model list. Check provider changes and drift, shadow-test additions, run the previous release as a regression control. | Ship only the scope that passes. Withdraw a stale version claim or return a broader label on drift. Keep a rollback artifact and a dated performance history. |

**Current position.** Pilot 5 is the last completed experiment. Pilot 6 was locked at f19793c. On 16 December its downloads were partial and no fresh Pilot 6 response collection was present. Do not infer that a model is ready from a filename. The previous Coder7B unknown result remains historical. A later known-class test needs new records. This plan does not authorize spending, a remote job or a change to the sealed evaluation.

## 4. Build the frontier data asset

The [review queue](../catalogue/frontier-review-2026-12-16.csv) separates 76 historical configurations from one newly documented version lead. These are leads, not 77 distinct models or a census. The historical source contains 20 organizations and 70 model labels. It overlaps in effort settings, releases, aliases and providers. All rows remain on hold. Some have multiple possible routes. The queue assigns the first review action only.

**First access sweep.** Cross-check [OpenAI](https://developers.openai.com/api/docs/models), [Anthropic](https://platform.claude.com/docs/en/models/overview), [Google](https://aistudio.google.com/docs/models), [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/), [Qwen](https://www.alibabacloud.com/help/en/model-studio/models), [Grok](https://docs.grok.com/developers/models) and [Mistral](https://docs.mistral.ai/models). Then reconcile Meta, Moonshot, Z.ai, MiniMax, NVIDIA, Amazon, Tencent, Xiaomi and every remaining organization in the queue. Add new providers regardless of leaderboard presence. As a concrete check, the historical DeepSeek Flash row points to an October version. [DeepSeek's current mapping](https://api-docs.deepseek.com/quick_start/pricing/) associates the same API name with V4.1-Flash-1214. Preserve both records and prohibit merging by alias.

The frontier track must include licensed open weights, authorized hosted snapshots, provider research partnerships and appropriately licensed public records with independently auditable labels. Check model-specific terms before collecting. A trial quota is not a research license. [Google's pricing page](https://aistudio.google.com/docs/pricing) illustrates model-specific free-tier exclusions. Do not automatically activate paid fallback, publish outputs or upload the private corpus. Explore Colab and Kaggle only within the [existing access plan](../research/pilot5-literature.md) and approval boundaries. Paid-only targets remain unsupported at ₹0. Prepare a separate costed access proposal if coverage stalls.

For each source, preserve the private request receipt, immutable ID evidence, endpoint, time, system and chat template, precision, effort, generation settings, actual tokens, stop reason and collection session. Independently hash the prompt, raw result, redacted result and transformation version. Allow separate permissions for inference, retention, training, benchmarking and redistribution. Keep privileged fields out of inference. Suspend exact attribution when an alias changes, and split time windows before retraining. Freeze an immutable cohort manifest at every comparison.

**Proposed feasibility budget.** For 12 eligible targets, 16 shared fresh panels × 8 prompts × 3 instruction conditions gives 4,608 requested answers. Add a matched second draw on four panels in all three conditions for another 1,152. Total 5,760, before invalids, with no paid calls. This checks completion, latency, agreement, collision rates and separability only. It is not the powered evaluation. Pilot the shortest informative subset before scaling any expensive provider. Record token distributions and latency by source. Cap each future batch using measured costs and remaining verified quotas.

Collect balanced short and long tasks covering coding, debugging, quantitative reasoning, structured output, multilingual text, long-context retrieval, creative constraints, natural dialogue and tool-result interpretation. Keep task difficulty independent of source. Hold out entire task families and later sessions. Generate private problem variants with independent answer keys. Use lawful human-authored material for natural passive tests. Group related prompts, users, documents, repos, edits and derived files before splitting. Pair identical tasks across sources and preserve failures. Match task and token opportunities across methods. Use separate exact-response, natural-length matched, format-normalized and edited controls. Never train on evaluation labels.

To separate model behaviour from infrastructure, run multiple models on each wrapper and the same model on multiple wrappers. Cross instructions, template, sampler, backend and precision one at a time first, then in combinations. Use matching original weights and rendering for runtime tests. Where only converted weights exist, call the comparison joint runtime-and-precision transfer. Require random-label, prompt-only, length-only, provider-only, metadata-only and formatting controls. Rebuild a dataset if metadata alone predicts identity beyond the randomized reference. Measure same-prompt repeats and task collisions before assuming additional answers help.

## 5. Proposed architecture and experiments

**MIRA should learn a comparison between an anonymous evidence set and verified reference sets.** Keep the flat multiclass head as a control. A reference bank gives a route to adding a newly released model without immediately retraining the entire engine. Whether it works must be tested on models held out of representation training, with independent enrollment samples and later queries.

1. **Response encoders.** Compare a sparse character branch, a small learned byte or code structure branch, a frozen semantic encoder and objective task indicators. Include controlled task context only in the active track. Fit a response-only alternative. Test whether prompt-conditioned models mostly recognize the task.
2. **Evidence groups.** Group repeats, variants and copied material by underlying task or project. Equal-weight independent groups are the baseline. Learn permutation-invariant pooling with within-group attention and a separate reliability score across groups. Cap each group's influence. Duplicate one answer 32 times and verify that confidence does not grow as if 32 independent observations had arrived.
3. **Reference comparison.** Store several prototypes per model for independent environments and domains. Compare cosine and shrinkage covariance distance with discriminative logits. Train supervised contrasts using same-source examples from different environments, different-source examples from the same prompt, and close siblings chosen strictly from training and development. Train model, family and optional effort heads jointly, keeping all candidates eligible through final scoring.
4. **Robust learning.** Compare ordinary empirical risk against training that gives extra weight to the lowest performing model and environment groups. Keep balanced batches and shrink estimates from small groups. Do not learn invariance to a factor unless held-out performance improves. A style difference can be legitimate evidence.
5. **Challenge policy.** Run the first fixed diverse block. Track the leading candidate, serious rivals, branch disagreement and whether removing any group flips the answer. Use development data to estimate which unused task is likely to provide evidence against the leader if a rival is true. Discount tests correlated with prior evidence. Recompute all scores after each answer, allow discarded candidates back in, and record correct-to-wrong as well as wrong-to-correct revisions. A policy that frequently changes its mind without a net gain fails.
6. **Decision.** Compare calibrated maximum probability, reference distance, energy, conformal prediction sets and a separate mixed-source check. At each authorized horizon output exact, family, ambiguous set or abstain. Track high-confidence mistakes separately. If uncertain, prefer further independent evidence within budget. Calibration at a fixed horizon does not guarantee valid sequential stopping. Evaluate complete stopped trajectories and reserve unseen families for blind rejection tests.

### How each addition earns its place

| Candidate | Matched comparator | Compute planning estimate | What would reject it |
|---|---|---|---|
| TF-IDF plus logistic | Length, punctuation, answer-only sparse control | 8,000 × 100 FP64 class weights about 6.4 MB, excluding vocabulary and fitting | High seen scores collapse under wrapper or normalization changes |
| Independent set model | Same response features with mean pooling | 1,024 to 64 projection and one 64-wide block, roughly 0.1M parameters before heads, under 1 MB FP32 weights at 100 classes | Duplicates raise confidence or worst-cell recall fails to improve |
| Frozen BGE plus reference bank | Sparse classifier and MiniLM on identical responses | Local BGE checkpoint about 133 MB. 100 models × 8 × 384 FP32 means about 1.23 MB excluding encoder | Enrollment fails on new siblings, or a cheaper baseline transfers equally well |
| Hybrid with challenge policy | Fixed order with the same hybrid, selected order with plain pooling, random and prior adaptive controls | Cache model features. Log added CPU/GPU seconds, peak memory, generation slots and actual tokens | Extra cost without replicated benefit, higher unknown acceptance or harmful reversals |

Estimates are arithmetic, not measured peak memory. Change one factor per comparison. The next architecture study should compare set attention against mean pooling on the same features, with paired fresh panels, the same optimizer budget and identical masks. Proposed minimum practical effect is +5 points on the prespecified lower-tail metric without more than a two-point loss in macro exact accuracy. Reject promotion if the confidence interval includes zero or the safety gates fail. Freeze after independent review. Preserve the original Pilot 6 comparison and decision rules separately. No further ensemble-weight sweep until an ablation identifies complementary errors. Keep the existing six-candidate, five-seed and two-CPU-hour search ceiling unless explicitly revised.

## 6. Decide what “best” means before training

Rank candidates on development by the mean recall of the weakest predeclared 10% of model-by-environment cells at full coverage. Use the minimum as a separate hard guard and break ties by macro exact accuracy, then calibration, then cost. Report the unshrunk minimum and cell denominators. A lower-tail average is more stable than choosing the single noisiest cell. Freeze the primary effect, tie rules and margin before an independent confirmation set. Evaluate active budgets 1, 2, 4, 8, 16, 24, 32 and 64, extending only on fresh panels. Compare methods with matched physical calls and separately with token caps. Do not trade correctness for speed in the main objective.

**Provisional release ambitions for the active benchmark** are planning choices, not measured performance or guarantees. Require all gates on the same frozen release. Distinguish targets from the statistical confidence needed to claim them.

| Dimension | Proposed target |
|---|---|
| Catalogue coverage | Public denominator and supported numerator by family, revision and access class. Claim complete coverage only at 100% of the declared dated universe. |
| Exact identification | ≥95% macro top-1 at full coverage at the predeclared long horizon. Worst environment ≥90%. Every supported model × required environment ≥85% recall. |
| Safety of an exact answer | ≥99% selective accuracy with ≥80% overall known coverage and ≥70% per model. Count every abstention. |
| Unknown rejection | ≤1% false acceptance separately on withheld families, siblings and later versions. Report known false rejection at the same threshold. |
| Calibration and drift | Compare NLL, Brier, calibration curves, confidence above .90 when wrong, accepted risk and class-level coverage before and after shift. Fail if an accepted model violates the risk gate in a later independent window. |

Choose thresholds only on known and unknown calibration cohorts. For low-risk claims use simultaneous one-sided bounds or a declared multiplicity hierarchy. If insufficiently powered, report insufficient evidence. For one independent binomial endpoint, zero false accepts in 299 independent units gives a one-sided 95% upper bound below 1%. This does not certify all families, many repeated responses from one model or every operating condition. Separate family sampling from within-family uncertainty. Where the supply of genuinely distinct unknowns cannot support a claim, report the narrower empirical scope.

Power each confirmatory phase using paired discordance, actual independent task roots, intracluster correlation, shifts, missingness, and the relevant minimum effect. Simulate the declared estimator with independent sessions and varied families. Use blocked resampling and multiway sensitivity across task, session and source. Report both a fixed-catalogue estimate and transfer to new models. A hundred orders from the same panel still provide one panel. Require independent verification of split isolation, provenance, calibration and the final paired calculation. The sealed final test is unavailable to developers and automated search.

## 7. Operating rules and next deliverables

* **First work block** — Verify each partially downloaded artifact against the lock, preserve retries, implement the scored policy and blinded audit, and complete Pilot 6. In parallel record the first-party identity, date, access and permissions for each priority lead. No new benchmark enters the sealed path.
* **First frontier checkpoint** — Deliver the dated provider inventory, eligibility ledger, independent enrollment and challenge sets, per-target completion and collision matrices, three simple baselines and a failure report. If no verified hosted coverage is available, explicitly label the scope and present the access gap. Do not substitute an unrelated local model.
* **First promotion decision** — Reproduce all scores from private evidence, run fresh-time validation, and document every class regression and high-confidence mistake. Publish nothing externally without approval. Reevaluate the contribution against [LLMmap](https://www.usenix.org/conference/usenixsecurity25/presentation/pasquini), [online sequential identification](https://arxiv.org/abs/2609.26193), [multi-resolution attribution](https://arxiv.org/abs/2610.28434) and [runtime fingerprinting](https://arxiv.org/abs/2605.29979). No priority claim for established components.
* **Ongoing maintenance** — Review upstream catalogs at each release and at least monthly during active development. Retire stale aliases and keep old snapshots for temporal checks. This is a proposed cadence, with no scheduled jobs or cost authorization.

Reproduce the dated queue and retrospective table offline with `.\.venv\Scripts\python.exe -m mira.frontier_plan`. This checks the frozen historical snapshot and existing Pilot 5 aggregate. It neither refreshes the web nor authorizes collection. Preserve dated records and create a new version for each refresh.
