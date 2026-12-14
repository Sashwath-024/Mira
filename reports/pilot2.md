# MIRA-DB pilot 2 | Controlled attribution across five deployments
14 December 2026 • Exploratory development experiment • ₹0 / $0 in services

**Hold expansion.** With both responses limited to 32 normalized bytes, differential features added one correct decision out of 260 over ordinary paired TF-IDF. The estimated change was +0.38 percentage points (95% domain bootstrap interval −1.85 to +3.20, paired two-sided sign-flip p = 1.000). This experiment does not establish a differential advantage. Some response patterns survived equal visible length, but formatting alone was competitive. No reliable semantic or deployment-independent fingerprint has been demonstrated.

[Source and license review](pilot2-models.md) · [Locked protocol](../research/pilot2-protocol.md) · [Full metric tables](pilot2-tables.md) · [Aggregate JSON](pilot2.json) · [Reproduction and dataset guide](../docs/pilot2.md)

## 1. Evidence and disposition

The pre-collection lock c3179e1 froze five Q4_K_M artifacts across three families, 32 new parent tasks and the primary comparison. Eight domains each contained four tasks, two with a formal-tone intervention and two with an irrelevant note. Baseline prompts were identical across deployments. Both variants had two seeded generations, giving 640 cells. A review before collection balanced the code generation and debugging subtypes. Leave-one-domain-out evaluation was implemented at 36308c9 during collection, before classifier training. No external preregistration, hyperparameter search, final test use or sealed data creation. The public GGUF revisions and SHA-256 values matched and all five templates rendered identical visible input strings for every prompt. All calls used local llama.cpp Vulkan on the RTX 4050 Laptop. The classifier ran on CPU.

| Deployment | First EOS /128 | Retried | Recovered | Still capped | Mean chars on complete blocks | CNN clips /116 |
|---|---:|---:|---:|---:|---:|---:|
| SmolLM2 360M | 128 | 0 | 0 | 0 | 165.9 | 7 |
| Qwen2.5 0.5B | 122 | 6 | 4 | 2 | 256.8 | 23 |
| Qwen2.5 Coder 0.5B | 112 | 16 | 8 | 8 | 357.8 | 34 |
| LFM2 350M | 128 | 0 | 0 | 0 | 245.5 | 16 |
| LFM2 700M | 127 | 1 | 0 | 1 | 278.7 | 13 |

* 663 attempts, 640 distinct cells, 629 usable individual responses. The 23 first attempts hitting 256 tokens were replayed once at 512 with the same seed. Prefix checks passed. All attempts remain in the private bundle. No capped text entered fitting or scoring. EOS measures termination, not correctness or completeness of reasoning.
* 29/32 complete blocks (90.6%) fell short of 31 required. Removing all 20 cells per failed parent also removed 49 otherwise valid answers. Full comparison coverage was 580/640 (90.6%). Parent 13, the museum label, had three failures. Parent 15, the dialogue, had three. Parent 25, the CSV task, had five. Programming and debugging retained all four parents.
* The strict panel additionally lost parent 1 (discount calculation), 5 (race order) and 7 (jar logic) because at least one answer was too short. All eight domains remained, giving 26/32 parents and 520/640 answers (81.25%). This cleared the separate length-panel minimum. **All six excluded parents were assigned the distractor intervention**, leaving 16 tone and 10 distractor tasks. Assignment was by parent. A failure on either A or B removes both. Differences between intervention types may therefore reflect task selection.
* First-pass failure analysis, post hoc: among generations with at least eight word four-grams, over half of the four-grams were repetitions in 6/22 capped versus 4/563 EOS responses. Repetition explains some failures plausibly. These are different length distributions, so there is no causal attribution. Raising the ceiling recovered 12/23, insufficient for the gate.
* The index records 49,154 input and 52,687 generated native tokens across attempts, including retries. Summed per-request wall time was 300.922 seconds excluding startup and loading. Tokenizers differ. Query caps and identical answered pairs are controlled; native token volume across methods is unequal.

## 2. Comparisons

All models received the same retained tasks. No classifier saw provider names, filenames, sampler metadata, prompt text, timing, padding lengths as an extra column or stop status. Each held-out family was unseen by the fitted vocabulary and classifier. Macro F1 and accuracy are computed from pooled out-of-fold predictions. Class prevalence was exactly uniform. Single-answer and paired methods have different denominators. Panel sizes below are single-answer counts.

| Method | Complete 580 | Normalized full 520 | Fixed 32 bytes 520 |
|---|---:|---:|---:|
| Majority | 20.0% | 20.0% | 20.0% |
| Character count only | 26.9% | 28.5% | 20.0% |
| Character TF-IDF logistic | 31.6% | 32.9% | 24.6% |
| Word TF-IDF logistic | 28.6% | 30.2% | 20.2% |
| Formatting control | 28.6% | 30.6% | 25.8% |
| Masked byte CNN, seed mean | 24.9% | 23.7% | 22.5% |
| Repeat A1+A2 | 32.4% | 32.3% | 21.5% |
| Ordered A+B | 36.2% | 36.5% | 24.6% |
| A+B plus interactions | 36.6% | 35.8% | 25.0% |

Interaction features are absolute differences and elementwise products appended to ordered TF-IDF vectors. They provide nonlinear terms to a linear classifier. They cannot create new observations. For the primary comparison, both models received exactly the same pairs. Draw one and draw two were weighted equally. The strict interaction arm scored 30/130 and 35/130 by draw. The pooled strict macro F1 was .248 versus .242 ordered. In full responses the difference was 106/290 versus 105/290 (+0.34 points, interval −3.00 to +4.64). Normalized full responses on strict parents gave 93/260 versus 95/260 (−0.77 points). No stable gain.

**What the repeat comparison measures.** The initial A+B models had twice as many training pairs as A1+A2. The single-A analysis scores a subset of the classifier fitted to both variants. A supplementary analysis matched training counts using only A1+B1 versus A1+A2. Strict scores were 29/130 with interactions, 21/130 ordered and 28/130 repeated. The interaction-minus-repeat difference was +0.77 points (interval −5.52 to +8.42). Complete scores were 48/145, 42/145 and 47/145. The strict A1+B1 calls used 36,952 input plus output tokens compared with 35,010 for A1+A2, excluding retries. Token accounting includes model-specific tokenization. An advantage over repeating has not been established.

## 3. Leakage audit and failure analysis

* Checks covered exact source and collector hashes, grid, per-cell settings, seeds, unique sessions, duplicate prompts and normalized answer overlap. Zero cross-parent prompt pairs reached the 0.85 string-similarity flag. This cannot rule out semantic overlap. Ten redundant normalized answers occurred in the complete panel, including three strings shared across labels. None matched a training string in another fold, even after strict clipping. Redaction triggered zero times. Repeat answers matched after normalization in 1/58, 2/58, 0/58, 0/58 and 0/58 comparisons in catalogue order.
* Equal-length inputs eliminate direct visible byte count. They also discard information. Comparing the same normalized parents, character accuracy dropped 8.27 points from 171/520 to 128/520. Prefixes averaged 5.39–5.89 whitespace-separated words depending on model. A punctuation/spacing control replacing word runs with a marker retained word count and boundaries and scored 134/520. This leaves formatting as a credible alternative explanation. Character classification minus length alone was +4.62 points under strict matching (exploratory paired p = .094). Matched prefixes cannot establish independence from every stylistic shortcut.
* Supplementary 32-byte character windows at the beginning, middle and end scored 24.6%, 26.0% and 23.8% on identical parents. No window was selected to replace the original analysis. The alphanumeric-only transform yields unequal residual lengths, so its strict 24.2% is a sensitivity check only.
* Full masked CNN scores for seeds 17, 43 and 91 were 21.4%, 24.8% and 28.4%. Strict results were 23.3%, 22.1% and 22.1%. Unmasked full mean was 25.3% versus 24.9% masked. Even a masked global maximum depends on the number of valid windows. 93/580 full responses exceeded the CNN limit of 384 bytes. This input clipping is distinct from generation censoring. No strict input was padded or clipped again. The small experiment cannot establish that CNNs are intrinsically unsuitable.
* Programming was a difficult held-out family. Full character classification gave 18/80, word classification 19/80 and interaction 8/40. Strict interaction also gave 8/40. The four prompts address generation and correction. They do not test whole-project attribution.
* Closely related Qwen checkpoints were poorly resolved. Full interaction classified 2/58 general and 32/58 coder answers correctly, with 27 direct swaps. Under strict matching the respective counts were 9/52 and 11/52, with 12 swaps and 72 predictions outside the pair. These are five-way counts. The strict LFM pair had 27/104 correct with 14 swaps. Strict Smol360 recall was 18/52. See all confusion matrices and class recalls in the appendix.

## 4. Statistical interpretation and decision

The unit of resampling was the held-out domain. Each interval uses 10,000 paired family resamples, retaining all source labels and repetitions. The sign-flip test enumerates 256 family sign combinations. The interaction advantage over ordered by domain in correct decisions was +2 math, +2 logic, −1 programming, −1 creative, −1 technical and zero elsewhere. Omitting math or logic reverses the estimate. Only eight clusters, overlapping training samples and selected complete blocks limit inference. The intervals are descriptive, not coverage guarantees. Secondary checks are exploratory, without multiplicity-adjusted discovery claims. An independent reviewer checked the counts, gate and sign-flip calculation.

**Recommendation.** Preserve this as a negative result. Before collecting more, redesign the problematic formats with finite constraints and cross each parent with both change types rather than confounding change type with task. For a future pilot, contrast response transitions in objectively verifiable properties such as correctness, parse validity and constraint satisfaction against repetition and shuffled pairs. Use disjoint diagnostic development prompts to establish likely completion rates, then freeze fresh parents, actual-token controls, a size-matched training design and a minimum effect. Include a common-wrapper replication. Do not expand, tune autonomously, or expose a final panel on this evidence.

The 640-cell corpus and failed attempts are private development data. Static text only, no execution of generated code, no publication, no paid API invocation. Original smoke results were preserved. See aggregate JSON for every fold, seed, model, artifact digest and supplementary control.
