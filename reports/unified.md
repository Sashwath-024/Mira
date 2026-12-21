# Unified Lab • 21 December 2026

[Open the local app](../Start%20MIRA%20Unified%20Lab.cmd) · [Detailed results and all 20 releases](unified-tables.md) · [Design](../research/unified.md) · [Exploratory follow-up](../research/unified-followup.md)

Paste a nonprivate answer without the question, speaker or model selector. Keep original punctuation. Choose **Compare** for a family estimate or an inconclusive result. **Show 20-way guess** reveals a separate forced prediction even when the family screen abstains. Both run locally on one reply, without calls to model services or answer history. They can disagree. Neither can establish provenance. Do not use these results for decisions about people.

## What changed for real conversations

On the exposed shared-chat sample the previous strict screen answered 157/731 known chats and got 153 right. The new screen answered 483/731 (66.1%) and got 460 right (95.2% of accepted known replies). Correct names per known attempt rose from 20.9% to 62.9%. At equal retention the previous family ranking produced 432 correct. Before abstention, new forced family accuracy was 659/731 and mean recall across the three platforms was 91.1%. These numbers concern historical platforms, not exact current releases.

| Shared chats | Known attempts | Retained | Correct retained |
|---|---:|---:|---:|
| ChatGPT | 600 | 380 | 363 |
| Claude | 31 | 26 | 26 |
| Gemini | 100 | 77 | 71 |

The new rule accepted 35/600 Grok replies versus 131 with the old strict filter. **Grok is now a known negative.** The model learned from 1,200 separate Grok threads and part of 300 calibration negatives. Results on a further 294 disjoint Grok threads were 20 accepted. Among 500 additional GPT threads 328 were retained and 318 correct. A separate 500-thread check found 317 correct of 330 retained. That last sample initially missed historical development exclusions. [Corrected result](unified-extra.json) supersedes the more_gpt entry in [the first screen file](unified-screen.json). All other entries reproduced.

The [Gata preview](https://huggingface.co/datasets/Gata-community/ChatGPT-RealUser-2.2M-preview) adds consented historical GPT-3.5, GPT-4 and o1 conversations. Of 600 preview rows, 465 passed parsing and filtering, 454 remained after overlap checks. The screen retained 222, of which 208 were correct. These 454 replies came from 84 contributors. A contributor bootstrap with 10,000 resamples and seed 931 gave 35.5–57.7% for correct accepted per attempt. This source cannot test multi-family accuracy, exact GPT-6 attribution or unknown rejection. [Replay](unified-replay.json).

**Rejection of unseen families remains unreliable.** The new rule accepted 434/884 Qwen tutoring answers versus 449 at equal prior retention. It accepted 72/100 DeepSeek Slovak answers versus 61, 46/200 pooled Qwen and DeepSeek instruction answers versus 24, and 15/88 Kimi document answers versus 13. The Kimi control shares documents with version fitting, though its own responses were withheld. Unrecognized versions from a known provider are still in scope for the family check. A high conditional accuracy among known replies is not a probability that an arbitrary accepted answer is genuine.

## Twenty-way experiment

The shared classifier fits all 20 labels using 2,137 masked replies. It compares every answer with the entire roster. Two sparse models learn word and character patterns. Their conditional losses use only the settings actually present in each source as competing labels during training. The app averages their scores. No prompt, timestamp, source or filename is a prediction feature.

The [RISE Humanities Data Benchmark](https://github.com/RISE-UNIBAS/humanities_data_benchmark), University of Basel, supplied 1,848 responses over 88 items and eight document tasks. Nineteen target settings and Grok and Kimi controls were matched by item ID. Selection was frozen from the [grid receipt](unified-grid.json) before fetching text. Labels are publisher settings, without independent proof of the serving revision or effort. Fable 5.2 did not have a matching run here. The December choice panel supplies all of its training replies. The earlier October writing study also contributes. This uneven source coverage can confound version with subject. The fit uses 1,285 RISE rows from six tasks, 600 choice replies and 252 writing replies. Unusable RISE cells, ties and tool-format outputs remain documented in the [audit](unified-audit.json). Some prompt and schema revisions differ across releases. JSON key ordering and whitespace are normalized on structured document tasks.

| Single-answer transfer | Correct | Interpretation |
|---|---:|---|
| Same-study choice holdout | 82/96 | Only four true labels, all 20 candidates active |
| Magazine pages | 10/190 | Always guessed Claude Sonnet 5 |
| Meeting minutes | 8/171 | Only nine distinct questions |
| Science | 102/920 | 14 true labels, 837 usable answers, 8.4% macro recall |
| Forms | 5/200 | All 20 labels present, uniform chance is 5% |

The [raw choice run](unified-exact.json) scored 85/96. Applying the app's JSON normalization to the choice responses changed 41 inputs and reduced this to 82/96. The two new held-out document tasks together scored 18/361, effectively chance. The [style challenger](unified-style.json) failed on science (0/920), so it remains an ablation. This departs from the proposed agreement display because a failed check should not be presented as evidence. Science and forms are evaluation-only exposed replays. All models share questions within benchmarks, and the number of independent tasks is small. No general version accuracy claim is warranted.

## Method, rights and reproducibility

* Downloaded only pinned metadata and selected public response files. The [RISE dataset](https://doi.org/10.5281/zenodo.23821532) licenses project-authored material under CC BY 4.0 and reserves third-party output rights. We used the reported text field only for local non-generative attribution. There are 610 tool-use finish records in the grid. These structured outputs differ from normal chat. No source documents, downloaded programs, service credentials, or raw API trace archives were needed. No redistribution of replies or weights.
* Gata preview is labeled Apache 2.0. Additional disjoint [ShareChat](https://huggingface.co/datasets/anoynsharechat/sharechat/blob/main/README.md) threads came from the local private projection. Checks use URL, normalized question and answer-prefix hashes. Translations, reposts, author dependence, imperfect redaction and platform exports can still affect results. No newly verified natural conversation set spanning all 20 releases was found. Refer to [prior conversation](fresh.md) and [frontier](current.md) reports for inherited source credit, notices and licenses.
* Family classification combines the old family stack with four-group character and word models. We preserved the [initial screen](unified-chat.json) and fitted a separate ridge membership score on a hash-selected half of the earlier calibration split. The remaining known half determined the 70% target threshold. The published baseline-matched comparisons use test-specific counts solely for diagnostics. No sealed split, hosted inference, paid service or automatic optimization. AI-assisted implementation and independent review. No former application was replaced.
* With the existing private workspace run the commands below. Inputs and private local checkpoints are required. Acquisition from scratch also requires the prior experiments and the pinned metadata and reply files. Run unified.rise metadata, schedule, download and unified.gata in the project environment before rebuilding in a separate copy. The style tokenizer initially failed because it supplied an iterator to a vectorizer requiring a list. The corrected run is retained. A UI timing check also prompted a guard while inference is busy. The hidden desktop check verified family display, version display and clearing. All 120 unit tests passed. The old smoke audit still fails with 2/12 usable blocks. The reproduction and dependency checks passed.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m mira.unified.chat
& $python -m mira.unified.exact
& $python -m mira.unified.screen
& $python -m mira.unified.style
& $python -m mira.unified.replay
& $python -m mira.unified.tables
& $python -m unittest discover -s tests
```

The next evidence needed is a matched set of independently versioned everyday responses, including unfamiliar providers excluded from every fit and threshold decision. Extra OCR or structured form rows cannot resolve the present failure on natural conversations.
