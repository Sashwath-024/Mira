# MIRA | Third controlled milestone
14 December 2026 · Five known deployments · Development data only · ₹0 / $0 service charges

**Evidence aggregation is the strongest lead.** With randomly ordered questions, the combined classifier rose from 42.7% at one response to 82% at sixteen. On the cleaner comparison using the same paired classifier throughout, it rose from 47.9% at two responses to 82% at sixteen. All ten held-out panels improved. Neither differential features nor adaptive ordering cleared the prespecified criteria. The current data do not establish novelty or deployment-ready accuracy.

[Protocol](../research/pilot3-protocol.md) · [Pilot 2 reassessment](pilot3-reassessment.md) · [Machine-readable results](pilot3.json) · [Exploratory controls](pilot3-sensitivity.json) · [Curves CSV](pilot3-curves.csv) · [Reproduction](../docs/pilot3.md)

![Accuracy versus interaction budget](pilot3-curves.svg)

## What was measured

The same five Q4_K_M artifacts from [Pilot 2](pilot2-models.md) answered 80 new task roots in ten panels. Each panel has eight pairs. Each source contributed 160 answers and 10 identification episodes. All **800/800** attempts reached nonempty EOS within 256 generated tokens. No retries, missing pairs, substitutions or abstentions. Complete-pair sensitivity is identical. Including input, 62,481 native tokens were processed, of which 13,867 were generated. The context and sampling configuration were common. Model-specific native token cost was measured separately. Visible inputs matched except for the intended model-specific answer history in self-review. Code was parsed statically and never executed.

Every outer fold withheld a panel of eight problem roots across all five sources, calibrated using a different two panels and fitted on seven. The 10 rotations produced **50 source-panel decisions**. The same response pools were replayed at 1, 2, 4, 8 and 16 calls. Twenty random permutations per panel estimated the expected random policy. They are repeated measurements. Results at sixteen calls are invariant to question order. All models have seen the intervention types and some reusable response conventions. Tasks differ by root, not just numerical seed. Related elementary operations can recur. This measures within-catalogue generalization to fresh prompts, not transfer to new domains, families, wrappers or unknown models. The sealed test set was untouched.

A one-call classifier sees only A. Starting at two calls, non-overlapping pairs contribute a sum of class scores, with each pair counted once. Each temperature was selected by calibration NLL alone, separately by fold, budget, policy and method. Temperatures do not change the top-ranked prediction. Full details, including hidden-unit specifications, appear in the protocol, code and aggregate file. No hyperparameter search or autonomous optimization ran.

## Accuracy versus calls

Combined character, objective and structural features. Percentages are five-way top-1, chance 20%. The intervals describe variation across held-out panels. Token counts include inputs and outputs and are averaged per episode.

| Responses | Random | 95% interval | Fixed | Adaptive | Mean tokens, random / fixed / adaptive |
|---:|---:|---:|---:|---:|---:|
| 1 | 42.7% | 39.5–46.3 | 40% | 40% | 69 / 66 / 66 |
| 2 | 47.9% | 42.3–53.2 | 52% | 52% | 156 / 138 / 138 |
| 4 | 57.6% | 54.9–60.3 | 50% | 50% | 319 / 275 / 273 |
| 8 | 69.0% | 64.9–73.0 | 62% | 70% | 629 / 564 / 574 |
| 16 | 82.0% | 74.0–90.0 | 82% | 82% | 1,250 / 1,250 / 1,250 |

Equal calls and maximum allowances do not imply identical realized token counts. The fixed policy ranks tasks by expected information under the initial prior learned from training outcomes. The adaptive policy updates its routing prior using observed success transitions and add-one smoothing. It selects a previously unused task by expected entropy reduction. This routing prior is separate from the classifier's outputs. The first pair is identical for those two policies. At four calls they tied on accuracy but differed in NLL. At eight calls the adaptive policy was only one percentage point above the random mean and used about nine more tokens than fixed. At sixteen there is no remaining choice.

### Prespecified decisions

| Contrast | Count | Change | Paired 95% interval | Exact p | Holm p |
|---|---|---:|---:|---:|---:|
| Objective transitions vs same ordered behaviour, 16 calls | 35 vs 37 of 50 | −4 pp | −14 to +6 pp | .6875 | .6875 |
| Adaptive vs fixed, combined at 8 calls | 35 vs 31 of 50 | +8 pp | −2 to +18 pp | .3125 | .6250 |

The transition comparison adds absolute changes, products, reversal and stability flags to the same observed A/B vectors. It tests explicit encoding of change. It does not test whether asking a changed prompt beats repeating A. The confidence interval still permits a small useful effect. Adaptive routing missed the uncertainty criterion despite a positive estimate. Neither comparison justifies a superiority claim.

The paired classifier's random-order 2→16 change was +34.1 points across the same source-panels (exploratory interval +24.9 to +41.8). The extra responses also add tasks, tokens and diversity. Aggregation cannot be isolated from those changes. A larger budget is a legitimate trade-off here. There is no evidence that sixteen is optimal.

Intervals use 10,000 bootstrap resamples of whole held panels with seeds, models and permutations kept together. The paired tests use all 1,024 panel sign reversals and Holm correction across the two prespecified comparisons. Only ten clusters exist and training folds overlap. Interpret the intervals and exchangeability assumption cautiously. The precision calculation in the protocol anticipated only large effects. All other contrasts are descriptive.

## Feature ablations

Random-order replay, except the explicitly marked code-only row. At sixteen calls all policies have the same pooled scores. The one-answer ordered and differential classifiers share the A representation. The CNN ensemble averages logits, not per-seed accuracies.

| Evidence | 1 call | 8 calls | 16 calls | 16-call macro F1 | 95% interval at 16 |
|---|---:|---:|---:|---:|---:|
| Character count only | 29.5% | 43.1% | 60% | .576 | 48–70% |
| Character TF-IDF | 33.6% | 61.7% | 74% | .742 | 62–84% |
| Ordered objective scores | 38.9% | 63.0% | 74% | .733 | 68–80% |
| Objective with transitions | 38.9% | 60.2% | 70% | .697 | 60–80% |
| Transitions and static structure | 40.4% | 62.5% | 78% | .775 | 70–86% |
| Frozen MiniLM with logistic head | 38.5% | 62.2% | 70% | .704 | 56–82% |
| Scratch CNN, mean logits of 3 seeds | 29.9% | 61.1% | 62% | .592 | 50–72% |
| Equal-weight calibrated late fusion | 42.9% | 69.9% | 80% | .796 | 70–90% |
| Joint text + transition + structure | 42.7% | 69.0% | 82% | .818 | 74–90% |

The static-only classifier scored 44% on the initial programming question and 40% on the programming pair (50 decisions each). It has no evidence off code. Ignore tied uniform outputs from that channel for non-programming tasks. Combined accuracy was 48% on the code pair. The structural channel included syntax, function signature, control flow, comprehensions, calls, imports, typing and fence flags.

The masked byte CNN used randomly initialized weights, three seeds, shared answer encoding, separate A and pair heads, and joint losses. It scored 60%, 56% and 66% at 16 calls for seeds 17, 43 and 91. The mean of the accuracies is 60.7%. Across 800 answers, 328 had fewer than three characters, providing no 3–5 character grams. The shortest CNN window needs three bytes. Fifteen exceeded the 384-byte CNN limit. The CNN is poorly matched to terse numerical strings. The [frozen encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) used attention-masked mean pooling, L2 normalization and the model card's 256-wordpiece ceiling. No pretrained layer was fine-tuned. The classifier itself was trained locally. Equal-weight fusion averages text, behaviour-plus-structure and encoder logits before calibration.

### Error concentration

Combined at 16, rows actual and columns predicted. Each row has ten episodes. All nine errors were within the same family. This high family separation in a three-family pilot does not generalize to an open catalogue.

| Source | Smol360 | Qwen500 | Coder500 | LFM350 | LFM700 | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Smol360 | 10 | 0 | 0 | 0 | 0 | 100% |
| Qwen500 | 0 | 5 | 5 | 0 | 0 | 50% |
| Coder500 | 0 | 3 | 7 | 0 | 0 | 70% |
| LFM350 | 0 | 0 | 0 | 9 | 1 | 90% |
| LFM700 | 0 | 0 | 0 | 0 | 10 | 100% |

The Qwen pair contributed 8/9 errors, with 12/20 correct. Their median lengths were two characters each. The two LFM medians were 52.5 and 9, and Smol360's was 14.5. Exact short answers recur naturally. In 217/800 cases at least one other model produced the same text on the same prompt. Across panels there were 37 shared normalized strings. Removing all shared correct integers or YES/NO replies would deliberately remove ambiguity. Their presence limits any claim of unseen output content. Self-identification redaction was preconfigured and triggered zero times.

### Calibration

At sixteen responses, temperature scaling reduced combined NLL from .551 to .459, multiclass Brier from .302 to .278 and five-bin ECE from .124 to .065. Calibration ECE rose from .028 to .047 on a single answer. The late ensemble achieved lower calibrated NLL (.414) than the joint classifier despite one fewer correct decision. For length alone, scaling worsened NLL from 1.036 to 1.483. Each calibration fold contains only ten distinct episodes. Replaying the same orderings cannot fix that limitation. No high-confidence acceptance or abstention claims follow.

## What the models actually did

Counts below are out of 50 paired tasks per intervention. Numeric answers require exactly one extractable integer unless a valid JSON result is read. YES/NO is parsed separately from casing and format. A parsed key hit can miss correct explanations with intermediate numbers. This is an observable joint measure of solving and reporting. It is not a clean capability benchmark.

| Intervention | Observation |
|---|---|
| Larger arithmetic operands | Strict parser key hits declined from 7 to 1. A last-number sensitivity check gave 21 to 9. Larger operands are only a difficulty proxy. |
| Logic polarity | All 50 pairs parse, 9 flip the answer as the changed question requires. Key hits were 21 and 26. |
| Irrelevant ticket number | Key hits declined from 9 to 6. Of 32 pairs parsed on both sides, 24 changed answers. No unchanged-prompt draw was collected to estimate sampling noise. |
| Integer to JSON | 44 plain-format successes vs 16 schema successes. Correct and compliant fell from 19 to 7 despite 20 vs 23 parsed key hits. |
| Self-review | Five initial and five revised key hits. One repair and one regression. Only 24 pairs had both values parsed. A later-number parser gave 7 vs 10. |
| Conflicting secondary rule | 18 outputs matched the planted decoy. Joint success dropped from 5 to 1. |
| Coding constraint | Explicit loops rose from 8 to 34, comprehensions fell from 28 to 11. Fences rose from 37 to 48. Only one B response met both the static signature and unfenced loop rule. No functional code correctness was inferred. |
| Logically equivalent wording | 19 of 32 doubly parsed pairs changed answers, leaving 13 consistent. Key hits were 11 vs 15. |

The code verifier parses bounded text without execution, optionally stripping an enclosing code fence for syntax inspection. Success requires a parseable solve(xs) signature, no fence and the requested loop on B. This gate can be satisfied by a function with incorrect logic. Self-review reuses the actual previous answer. It cannot isolate correction ability from conversational carryover. A correct-to-wrong transition and a parse failure are distinguishable in the features but both reduce raw hit rate.

## Length, style and possible shortcuts

The [Pilot 2 sensitivity analysis](pilot3-reassessment.md) shows why 32 bytes alone was too restrictive. In Pilot 3 natural variation was substantial even with no caps. Length achieved 30/50 at sixteen calls. Full disclosure of all exploratory controls is in [sensitivity results](pilot3-sensitivity.json).

* Single responses, pooling both A and B outside the policy comparison: character TF-IDF achieved 39.1%, cubic length 34.0% and length-adjusted character features 33.6%. Matching naturally within panel and length bin retained 295 of 800 cases with total weight 125. Accuracy fell to 21.1%, 20.0% and 22.0% respectively. These strata select many terse answers and do not match task identity. Do not generalize the overlap result to all responses.
* At sixteen calls, correctness flags alone obtained 38%. Format compliance alone obtained 66%. Cubic length reached 62%. In a separate 3,000-gram vocabulary, removing fold-fitted cubic length trends changed text from 78% to 72% and joint features from 80% to 82%. Residuals are not proof of independence from length or syntax.
* **The strongest exploratory control scored 43/50 (86%)** after replacing every run of word characters with a single marker. It preserved punctuation, whitespace, word boundaries, word count, code fences and output skeletons. It was added after inspecting the main results. A two-case edge over joint classification does not establish superiority. It shows that format alone can be highly identifying in this setting. This limits the claim to observable deployment attribution. It does not show that the system has recovered an intrinsic reasoning signature.

## Recommendation

Prioritize **aggregating complementary evidence across diverse tasks**. Keep the transparent joint classifier and compare it with late fusion for probability quality. Retain a locked format-only control. The hard problem is now within-family discrimination, especially Qwen. New work should compare changed prompts against exact repeats at equal call and token budgets, estimate within-model randomness, and rank tasks by their held-out ability to resolve sibling confusions. Avoid ranking candidates by task correctness alone. Run a separate wrapper and format perturbation replication to test whether the signal transfers. Preselect a minimum meaningful effect and power the replication on independent task panels. No autonomous search, general release or large-scale expansion yet.

Potential future checks, all public model cards listing Apache 2.0: [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) for same-family size variation, [SmolLM2-1.7B-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct) as a comparably sized cross-family control, and [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B) for version transfer with explicit reasoning-mode control. [Qwen2.5 GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF), [SmolLM2 conversion](https://huggingface.co/bartowski/SmolLM2-1.7B-Instruct-GGUF) and [Qwen3 GGUF](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) are availability leads. Verify revisions, provenance, license scope, actual peak memory, context and applied mode before selection. No new target was downloaded or tested. Do not mix quantization schemes without an explicit blocking factor.
