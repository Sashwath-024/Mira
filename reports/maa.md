# What MIRA can borrow from other identification projects

**Decision** Keep the four-label character classifier as the reference for future family comparisons. A small byte-level likelihood model failed to reproduce the benefit reported for a much larger neural system. None of these classifiers reliably rejects an unfamiliar source. Leave the desktop preview unchanged.

## Projects reviewed

| Project | How it works | What transfers to MIRA |
|---|---|---|
| Ko et al., [ATLAS](https://komseok0109.github.io/ATLAS/) and [implementation](https://github.com/komseok0109/ATLAS) | One English document. A Qwen2.5-7B backbone with learned source conditioning and LoRA scores text under each family, limiting extreme token contributions. The authors report 74.27% on five families when domain and version both change. | Use paired seeds across families and deliberately hold out versions and writing tasks. Investigate learned source conditioning on shared text. Their number is for a different task and training set. |
| Pasquini et al., [LLMmap](https://www.usenix.org/conference/usenixsecurity25/presentation/pasquini) | Authors report over 95% across 42 versions using eight active interactions. | Relevant to MIRA's optional questioning mode. Eight independent interactions cannot be assumed equivalent to eight parts of one answer. |
| Uchendu et al., [TuringBench](https://arxiv.org/abs/2109.13296) | A 20-label benchmark including human and older generated writing. | Separate human detection from attribution. Its historical labels cannot establish performance on today's apps. |

## What we actually used

Credit Minseok Ko, Hyunseok Lee, Woomin Song, Beomjun Kim, Jinwoo Shin and Kunwoong Kim. [MAABench](https://huggingface.co/datasets/ming9999/maabench), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), [pinned files](../mira/single/maa_source.py). Private noncommercial evaluation only. We masked response markers, grouped rows by seed and summarized predictions. No raw data in Git, app enrollment, model fitting on these files, remote inference or paid services. Reported version identifiers may be routing aliases. No independent verification of serving identity. No use for decisions about people.

The [protocol](../research/maa.md) was locked before scoring. The two test files contain 51,315 answers, grouped into 3,421 seeds with 15 answers each. Every seed has five families and three versions per family. Each prediction sees one answer only. The balanced forced-choice comparison covers 20,526 GPT and Claude answers. The other 30,789 answers test rejection. English documents of roughly 80–240 words are a limited sample of real usage.

All training used the same [14,300 historical benchmark answers](single.md). The original character model sums its four class probabilities into two families. The direct binary model uses the same features. The statistical adaptation estimates next-byte probabilities from the preceding three bytes and averages clipped log ratios. This is an implementation of one idea from ATLAS. It lacks the learned representations, adapters and matched training corpus. Its failure cannot establish how full ATLAS would perform.

## Results

The benchmark names describe shifts from MAABench's own training partition. MIRA trained on a different publisher, so even the version file changes other factors. Chance is 50% for family classification. Neither test measures exact release accuracy.

| File and method | Family accuracy | Known coverage | Accuracy when accepted | Gemini accepted | Mistral accepted | Llama accepted |
|---|---:|---:|---:|---:|---:|---:|
| Joint · pooled character | 62.51% | 83.41% | 65.34% | 87.05% | 83.65% | 84.13% |
| Joint · direct character | 59.43% | 83.59% | 61.69% | 87.05% | 84.80% | 84.15% |
| Joint · clipped likelihood | 51.77% | 98.29% | 51.87% | 99.21% | 97.55% | 97.83% |
| Joint · raw likelihood | 56.66% | 98.40% | 56.79% | 99.33% | 97.78% | 98.06% |
| Version · pooled character | 67.37% | 83.65% | 70.32% | 80.76% | 82.29% | 82.36% |
| Version · direct character | 64.24% | 83.93% | 66.67% | 80.88% | 80.15% | 82.93% |
| Version · clipped likelihood | 50.93% | 94.77% | 50.97% | 95.34% | 94.81% | 95.19% |
| Version · raw likelihood | 54.97% | 95.36% | 55.17% | 95.94% | 95.34% | 95.94% |

**Primary result.** Clipped likelihood minus direct character was −7.66 percentage points on joint (95% paired bootstrap interval −8.67 to −6.60). Resampling kept all versions and both families of each seed together. The likelihood model favored Claude heavily, identifying only 5.41% of GPT answers and 98.13% of Claude answers. Confidence in a binary choice did little to detect unfamiliar families.

**Important limitation.** The pooled character model got 5,405 of 8,646 known joint answers right. After rejection it displayed 4,712 correct decisions out of 7,212 accepted. Its accuracy by version pair fell from 73.8% to 62.1% to 51.7%. This is descriptive. Version, settings and route may all change together. A version holdout should remain mandatory for a credible result.

Two invalid version-file answers were retained as misses where known and rejected. No seed keys or complete normalized strings were shared across the files. No exact normalized training answers or 12-word contiguous training phrases matched. These screens cannot rule out paraphrases. See [aggregate counts, labels and intervals](maa.json).

## Next experiment

Train an actual source-conditioned neural model on a separate permitted corpus with GPT, Claude and Gemini represented on the same tasks. Hold out complete task families, versions and a second publisher before tuning. Compare at the same rate of accepted known responses. Add a separate measure of how well the text fits any enrolled source. Keep these two files as exposed research checks. One reply from each personal account cannot substitute for that corpus.

## Reproduction

With the existing MIRA environment and private historical assets, run the following in the project root. The first command verifies local files or fetches only missing pinned test files. The second refits the two research alternatives and compares aggregate results with the saved report. AI assistance covered source review, implementation and analysis. Independent review checked the formula, pairing and completeness of the historical fit grid. Incremental spend ₹0.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m mira.single.maa_source
& $py -m mira.single.maa
& $py -m unittest discover -s tests
```
