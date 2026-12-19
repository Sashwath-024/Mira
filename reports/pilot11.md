# MIRA 11 • GPT, Claude and Gemini response trials

**External replay, 19 December 2026.** MIRA can distinguish published response groups very well in one narrow task. That success did not transfer consistently to questionnaires or to unmatched questions. No commercial account was used and no hosted product is enrolled. Service spend ₹0.

[Interactive results](pilot11.html) · [Locked protocol](../research/pilot11-protocol.md) · [Main metrics](pilot11-ground.json) · [Questionnaire metrics](pilot11-psych.json) · [Replay instructions](../docs/pilot11.md)

## What was tested

The same frozen verifier used for the local studies compared each anonymous response to two other responses per candidate to the same question. It did not learn from these records. The experiment tests whether the scores recover a publisher's setting label. It does not establish which provider actually served a request. A setting can bundle checkpoint, route, generation parameters and reasoning effort. Treat release names below as reported labels only.

* **Word task.** Credit cyrusae, [The Grounding Gap, Experiment 1 reproduction](https://huggingface.co/datasets/cyrusae/grounding-gap-exp1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [receipt](pilot11-ground-source.json) records route and version fields. We kept the publisher's own paper-variant answers for 293 words, ten runs, nine known and three stress settings. We hashed the words, kept final answers, run and stop status and excluded traces, judges and other metadata from scoring. Three native Claude settings had served IDs in the released records, including a dated Opus 4.5 ID. The six GPT and Gemini settings were routed requests with missing served IDs. We cannot verify those snapshots. The common prompt variant and word are publisher keys, not byte-for-byte captures of every transmitted prompt.
* **Questionnaire.** Credit heihei, [LLM Psychology Raw Experiment Data](https://huggingface.co/datasets/heihei/llm-psychology-raw-data), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We kept only the default condition, prompt hashes, sample index, answers and error status from eight sources, 221 questions and five samples. [All item IDs and prompt hashes aligned](pilot11-check.json). The [receipt](pilot11-psych-source.json) records file labels. There is no independent serving receipt or per-answer finish status. An error-free record may still be incomplete.

The two studies contributed 35,160 and 8,840 records respectively. Of 44,000 records, 33,000 have GPT, Claude or Gemini labels. The remaining 11,000 are stress sources. No new label was used as supervised ground truth. Only derived records remain in private local storage. No raw answers are included in Git or in the interactive report.

## Main results

An episode consists of answers from a single reported setting and run to distinct questions. Each budget uses the same prefix for every source and method. Exact accuracy counts the first choice before rejection. Family accuracy counts the provider family of that choice.

| Study | Replies | Exact | Family | Simple text cosine | Known accepted | Correct of accepted | Unfamiliar accepted |
|---|---:|---:|---:|---:|---:|---:|---:|
| Words | 1 | 1542/1944 | 87.1% | 1409/1944 | 1691 | 1441 | 382/648 |
| Words | 2 | 1804/1944 | 95.9% | 1651/1944 | 1732 | 1668 | 168/648 |
| Words | 4 | 1906/1944 | 99.0% | 1827/1944 | 1752 | 1746 | 31/648 |
| Words | 8 | 1938/1944 | 99.8% | 1913/1944 | 1706 | 1706 | 0/648 |
| Questionnaire | 1 | 148/378 | 57.7% | 162/378 | 326 | 141 | 109/126 |
| Questionnaire | 2 | 233/378 | 75.7% | 250/378 | 318 | 211 | 103/126 |
| Questionnaire | 4 | 278/378 | 84.7% | 310/378 | 353 | 268 | 105/126 |
| Questionnaire | 8 | 300/378 | 89.2% | 330/378 | 344 | 286 | 83/126 |

The primary four-answer comparison favored MIRA by **4.06 percentage points** on words (95% paired panel interval 2.93–5.30, exact two-sided p = 1.19 × 10⁻⁷ under method exchangeability). The questionnaire result reversed direction. MIRA trailed cosine by **8.47 points** (descriptive interval −15.08 to −2.12). Chance under uniform guessing was 11.1% and 16.7% respectively. Broad claims of superiority are unsupported.

### Four-answer exact recall by reported family

| Reported groups | Word task | Questionnaire |
|---|---:|---:|
| GPT | 96.8% | 63.5% |
| Claude | 99.7% | 92.9% |
| Gemini | 97.7% | 64.3% |

The word task labels were GPT Luna, Terra and Astra routes, Claude Opus 4.5, Opus 4.6 and Sonnet 4.6, and Gemini 2.5 Flash Lite, 3.1 Flash Lite Preview and 3.8 Flash. Questionnaire labels were GPT‑5.2 and GPT‑5.5, Claude Opus 4.6 and Sonnet 4.6, Gemini 3 Flash Preview and 3.1 Pro Preview. Settings and prompts differ across studies, confounding cross-study comparisons. The figures cannot rank provider quality or establish the existence or availability of a provider release.

### Rejection

At four replies, the word study accepted 90.1% of known cases, with coverage as low as 68.1% for one setting. It accepted 12 DeepSeek, eight Llama and 11 Gemma cases out of 216 each. The questionnaire accepted 93.4% of known cases but also 60/63 DeepSeek and 45/63 Kimi cases. On the word task even zero observed false accepts at eight answers cannot establish safety for new model families. Thresholds were calibrated separately for each dataset and budget on different questions and were never exported.

## What could explain the scores?

* Case and punctuation normalization gave 98.4% and 71.2% at four. Swapping the first and last two reference runs gave 98.8% and 67.9%. These are descriptive checks only.
* In a post hoc control, pairing replies with the wrong questions from the same partition reduced accuracy to **16.8% and 33.6%**. This is strong evidence that matching the question matters. No passive chat-identification claim follows.
* Dropping the text of every query matching any candidate reference exactly left 1,811 word and only 136 questionnaire episodes with any evidence. Counting all empty episodes as errors yielded 1,625/1,944 and 93/378. Repeated short replies matter. We cannot distinguish caching from stable outputs. A broader identity mask left both four-answer counts unchanged. See [word controls](pilot11-ground-sensitivity.json) and [questionnaire controls](pilot11-psych-sensitivity.json).
* We preserved ties with a seeded common permutation. There were 22 tied first places in the four-answer questionnaire and zero on words. No timing, route, reasoning or label field entered the model. No explicit reasoning-channel delimiters were found in the projected responses. A text check cannot rule out all pipeline artifacts.

## Reliability and decision

The main study used 72 calibration words and 216 assessment words. The questionnaire used 48 calibration and 168 assessment items. Five additional keys per study were counted for source auditing only. Original exact hashes were used for deterministic ordering. An independent check found no normalized word collisions. Two word responses stopped for length and supplied no evidence. Statistical units were 27 and 21 panels, with all runs and labels resampled together. Intervals use 10,000 resamples conditional on the reference bank, repeated templates and publisher settings. The many episodes are not independent provider deployments.

Both scoring passes agreed. Separate AI review confirmed the primary numerical results and stress counts. AI assistance covered implementation, analysis and reporting. No paid inference, model retraining, publishing or sealed evaluation. The local app remains unchanged. The next priority is independently documented direct-provider snapshots, multiple task domains and rejection that survives short repeated answers. No production promotion.
