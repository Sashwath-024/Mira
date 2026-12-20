# Can a source-conditioned network identify one reply?

**Decision** Retain the model for private, noncommercial research. Its combination with MIRA improved single-answer family identification on matched benchmark tasks. It failed to generalize to other published text. Do not use this system for identity verification, academic integrity or decisions about people.

[Lab guide](../docs/atlas.md) · [Protocol](../research/atlas.md) · [Tables](atlas-tables.md) · [Metrics and confusion matrices](atlas.json) · [Post-result checks](atlas-check.json) · [Input counts](atlas-data.json) · [Overlap audit](atlas-overlap.json)

## One answer, five candidate families

The model scores GPT, Claude, Gemini, Mistral and Llama. A uniform guess gives 20% on a balanced five-family set. Each prediction sees the visible response alone. Forced accuracy counts the top choice before either evidence check. The last two columns show what happens when both checks must pass.

| Setting | Full character | Neural clipped | Combined correct | Combined accuracy | Known replies retained | Right among retained |
|---|---:|---:|---:|---:|---:|---:|
| Familiar tasks and versions, fresh items | 92.6% | 84.8% | 955/1,000 | 95.5% | 808/1,000 | 794/808 |
| Fresh patent and forum writing | 76.3% | 73.7% | 1,184/1,500 | 78.9% | 1,096/1,500 | 913/1,096 |
| Newer versions | 65.4% | 58.8% | 795/1,200 | 66.3% | 706/1,200 | 513/706 |
| Newer versions and new tasks | 51.7% | 54.0% | 323/600 | 53.8% | 334/600 | 193/334 |

**Primary comparison.** Fusion gained 40 correct answers over full-text character classification on unfamiliar tasks. The gain was 2.67 percentage points (95% paired bootstrap interval +1.13 to +4.20), +2.8 on patent and +2.53 on forum answers. The 10,000 resamples kept each five-answer seed together within each domain. The interval describes these domains with one trained model. The gain missed the prespecified >5-point requirement. The confidence-only filter retained 81.4% of known replies, below 85%. The rejection targets failed as well.

**Did the neural model add value?** The [exploratory ablation](../research/atlas-check.md) refit the same validation combiner with only character and shape evidence. It achieved 74.8% on the 1,500 new-task answers. Adding both neural signals gave +4.13 points (descriptive paired interval +2.73 to +5.53). The standalone neural network scored 73.7%. Combining different signals helped on these examples. The ablation was designed after seeing the primary scores. It cannot isolate the individual effects of the prefix, adapters or clipping.

**Versions matter.** For the training versions on the new tasks the combined model identified 299/300 GPT, 293/300 Claude and 234/300 Gemini answers. When both versions and tasks changed, it identified 66/120 GPT, 110/120 Claude and only 8/120 Gemini answers. It called 109 of those 120 Gemini answers Claude. The model is especially sensitive to a change of release or route.

## The external failure

Two previously exposed, separate publishers supplied challenges with different text and settings. The predictor still had five choices. Neither challenge is a balanced two-way classifier comparison.

* On [Desai et al.](single.md) data, only 81/360 GPT and Claude answers were classified correctly. With the confidence check alone, 73.3% of Qwen and 93.3% of Grok answers were accepted as one of the five families. Adding the absolute likelihood check reduced that to 30.0% and 35.6%. This retained 139/360 known answers and got 37 of those 139 right. With the lab's additional minimum-length guard, it retained 107 known answers and got 5 right, accepting 27/90 Qwen and 12/90 Grok answers. Short outputs carried some of the correct decisions.
* On [Julien Mer's MIT benchmark](https://github.com/julienmerconsulting/llm-determinism-bench) ([license and receipt](single-external-source.json)), only 61/465 answers were correct (13.1%). GPT scored 58/186 and Claude 3/279. Equal weighting of the two families gives 16.1%. Both checks plus the length guard retained 111 answers. Only five of those were correct. This challenges the usefulness of the evidence checks outside MAABench. The test uses the first 192 tokens for the neural component and the full reply for other features. No complete normalized text matched the training set.

These are historical publisher labels. No live service was queried and no backend identity, subscription, private reasoning setting or precise version was confirmed. The results are consistent with sensitivity to genre, formatting, length, model version and generation conditions. The experiment cannot distinguish their individual causes.

## What was built

The independent implementation follows [Ko et al., ATLAS, Appendix B](https://arxiv.org/abs/2610.19583). A frozen [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) replaces the paper's Qwen2.5-7B. The local GPU has 6 GB of memory. The paper's full-size run was not reproduced. All 30 layers have asymmetric rank-16 adapters on query, key, value and output projections. The down-projection is shared, with separate up-projections and a learned prefix for each source. There are 4,795,200 trainable parameters. The prefix predicts the first token. The training objective averages next-token negative log likelihood over valid tokens per reply for its true source.

At inference, all five source conditions predict the same tokens. For each candidate, the model sums positive log-likelihood advantages of competitors, negates and divides by temperature, then exponentiates. It averages across tokens and temperatures 1, 2, 4 and 8. MIRA fuses these scores and mean raw log likelihood with character and formatting logits using standardized, centered features and logistic regression. Decision scores are not calibrated probabilities of identity. The private lab applies thresholds on peak fusion score and maximum mean log likelihood. Each threshold was set separately at the lower tenth percentile on known calibration answers. Their intersection may reject more than 10%.

**Optional question selection.** Inspired by [LLMmap](https://www.usenix.org/conference/usenixsecurity25/presentation/pasquini), the [separate genre heuristic](../research/atlas-followup.md) chooses a task for a closely competing pair using only validation data. On a two-candidate proxy across ten pairs, choosing the validation-preferred genre scored 99.2%, against 97.7% averaged over genres and 96.3% on news. Those are character-model comparisons on existing labeled text. The new prompts have not been validated on live apps or ambiguous cases. No second reply enters any single-answer result.

## Provenance and safeguards

Credit Minseok Ko, Hyunseok Lee, Woomin Song, Beomjun Kim, Jinwoo Shin and Kunwoong Kim for [MAABench](https://huggingface.co/datasets/ming9999/maabench), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Private noncommercial research only. [Input pins](../mira/atlas/intake.py) and [older test pins](../mira/single/maa_source.py) refer to the same revision. The ID training file supplied 250 seeds for each of four genres, five sources per seed, totaling 5,000 replies. ID validation provided 800 separate fusion and 800 calibration examples. The published ID test and domain partitions supplied the fresh comparisons. The older version and joint files remained evaluation only. Their 80 and 40 chosen seeds reappear in the corresponding test partitions, so the rows of the table are related. No pooling across them.

Before fitting, the data builder screened normalized response hashes and seed IDs from evaluation to exclude collisions from fitting and validation. No selected training or validation seed, full normalized answer or 192-token sequence overlapped another partition. Prompt strings and independent serving receipts were unavailable. Paraphrases or template reuse remain possible. We masked model names and truncated neural inputs to 192 tokens, affecting 4,435/5,000 training examples. The span-matched character control uses the corresponding visible prefix. This source-dependent truncation is a limitation. All sampled evaluation rows were usable. The earlier smoke study still fails its old completion criterion and contributed no training replies.

**Execution.** Seed 42, three epochs, 189 optimizer steps, FP32 adapters, BF16 backbone. Training took about 268 seconds on the local RTX 4050, with mean loss 2.979, 2.881 and 2.850. A missing import and an unavailable optional kernel interrupted startup before fitting. The recorded run uses native operations in offline mode. No hyperparameter search, external compute or paid calls. Incremental service spend ₹0. The primary design was committed at 732507e and the training code at 4974778.

**Verification.** The final adapter checkpoint reproduced scores on reload. Three inference batches were scored twice. Replaying the stored outputs reproduced the complete aggregate report. A desktop check agreed with batch rankings and acceptance on 15 sampled answers. This was one training seed. AI assistance covered engineering, analysis and writing. A separate AI reviewer checked implementation and aggregate arithmetic. Raw texts and learned weights remain outside Git.

## Next experiment

Collect matched natural replies from several sources and versions per family, with reliable routing labels. Hold out a new publisher and close sibling versions. Balance genre and length across families and test short chat, long prose and code separately. Evaluate false acceptance and correct retained answers on those new inputs before choosing a new model. These findings favor spending the next training budget on diversity and comparable labels over a larger backbone alone.
