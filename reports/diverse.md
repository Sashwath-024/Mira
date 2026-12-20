# Did more varied training data help MIRA?

**Yes on the original failure case and on new tutoring problems. The model still cannot verify an arbitrary reply.** Preserve the earlier applications. Use the new [private lab](../docs/diverse.md) only for noncommercial research. Every comparison uses one visible answer and the same five possible families. There is no prompt, conversation history or user identity at prediction time.

[Study design](../research/diverse.md) · [All methods and display statistics](diverse-tables.md) · [Full results](diverse.json) · [Training audit](diverse-audit.json) · [Text overlap and length](diverse-sensitivity.json)

## The original 13.1% result

On the same 465 answers to 93 prompts in [Julien Mer's benchmark](https://github.com/julienmerconsulting/llm-determinism-bench), the old fusion got 61 right and the new one got 147 right. Forced first-choice accuracy rose from 13.12% to 31.61%. The paired difference was +18.49 percentage points (95% interval +10.11 to +26.67, resampling prompts). This is an exposed replay. The five candidates always included Gemini, Mistral and Llama although the true families here were GPT and Claude. On this particular distribution, always answering Claude would score 60%. The observed gain does not establish a useful general detector.

The old model's errors were not simply confusion between GPT and Claude. It often assigned replies to an absent family. In a length-sorted diagnostic it called 297 of the 465 replies Mistral. The old training documents were mostly controlled English prose. Here, 287 replies were shorter than 20 words. Changing training data and learning methods together prevents causal attribution to one factor.

| Same answers | Previous correct | Updated correct |
|---|---:|---:|
| 20 words or longer | 9/178 | 105/178 |
| Under 20 words | 52/287 | 42/287 |
| No normalized answer or full neural input match to fitting data | 47/406 | 147/406 |
| Matched short answers | 14/59 | 0/59 |
| GPT | 58/186 | 97/186 |
| Claude | 3/279 | 50/279 |

Each pair of rows partitions the same 465 answers. The gain came from longer responses. Twenty-nine identical answer strings had conflicting family labels. Even choosing the majority label for every exact masked string using the answers themselves could only get 410/465 right. This upper bound is specific to this sample.

**Abstention.** With the lab's length guard and both evidence checks, the new model displayed 88/465 rankings in the original batched replay. Of those, 55 were correct (62.5% among displayed, 11.8% of all attempts). The old model displayed 111, with 5 correct. The system abstains frequently and still makes confident mistakes.

**The strongest baseline here was the word model.** It got 205/465 (44.09%) before rejection. Its score threshold retained 181, with 129 correct. It was one of several prespecified comparisons. Choosing it after seeing this benchmark would overstate its expected performance on new data. The lab exposes it as a separate control. No test labels were used to retrain the combiner.

### What happens when pasting one reply at a time?

The [single-item check](diverse-single.json) and [word-model replay](diverse-word.json) used every Mer answer individually. This is a post-result implementation check on the same data. No additional model calls were made.

| Lab mode | First choice before filtering | Results displayed | Correct among displayed | Correct per attempt |
|---|---:|---:|---:|---:|
| Earlier combined | 62/465 (13.33%) | 111/465 | 5/111 | 1.08% |
| Updated combined | 153/465 (32.90%) | 93/465 | 58/93 | 12.47% |
| Word only | 205/465 (44.09%) | 147/465 | 117/147 | 25.16% |

The word model displayed a choice on 31.6% of these attempts. The 79.6% accuracy among those choices is conditional on that limited coverage. It cannot be treated as overall accuracy.

The [order check](diverse-order.json) found that sorting batches by length changed 11 prior and 27 updated decisions relative to the original order. Restoring the original order for both models recovered the 61-hit baseline. Length-sorted batches scored 62 and 144. Individual processing scored 62 and 153. Reduced precision and padding are plausible contributors. No other reply is supplied as context. We retained all runs and used the [original-order comparison](../research/diverse-replay.md) throughout the main report.

## Independent publishers and regressions

| Measure | Previous | Combined | Word only |
|---|---:|---:|---:|
| Tutoring, primary group-balanced score | 36.44% | 44.19% | 47.81% |
| Tutoring, pooled over 5,304 known attempts | 40.25% | 56.52% | 57.37% |
| Slovak questions, 300 known attempts | 4.67% | 50.67% | 57.00% |
| Short memory answers, 400 attempts | 31.50% | 31.75% | 13.75% |
| Held-out AlpacaEval instructions, 500 known attempts | 22.20% | 65.40% | 60.00% |
| Earlier MAABench domain test, 1,500 attempts | 78.93% | 72.87% | 66.00% |

The first two rows describe the same answers. On [SENSUS](https://huggingface.co/datasets/Lorm-Labs/sensus-bench-2.0), each case has three GPT settings, two Claude settings and one Gemini setting. The primary measure averages settings within each family, then families within case, cases within problem and the 343 problems equally. The gain was +7.74 points (95% paired interval +5.92 to +9.57). There were 15 infrastructure failures and two truncated Gemini records without visible text. All 17 counted as incorrect and rejected. Recall changed from 44.42% to 91.29% on GPT, 43.16% to 23.53% on Claude and 21.95% to 18.21% on Gemini. Pooled accuracy gives GPT more influence.

Julis includes one question ID with a prompt difference. All 100 IDs were retained. Language, publisher, model version and task effects cannot be separated. The memory data consist of only ten conversations. Both are descriptive checks. AlpacaEval uses held-out instructions from a training publisher. The prior domain test is exposed. No global accuracy is estimated.

**Unknown detection failed.** The combined score threshold accepted 672/884 Qwen tutoring replies (76.0%) at 75.5% known coverage. The word classifier accepted 845/884 (95.6%). Even with both checks and the display guard, 54/100 DeepSeek answers in the Slovak benchmark received a known label. No candidate is safe to use for identifying people, judging originality or verifying model versions.

**Decision.** The primary gain passed the five-point requirement but the study failed its overall gate on coverage, unknown acceptance and a 6.07-point decline on the earlier domain test. The five-family candidate list has only been fully represented in the two same-publisher tests. This study cannot establish performance across all current frontier models or live chat applications.

## Training and measurement

The [source records](diverse-sources.json), [supplementary pins](diverse-extra.json), [data counts](diverse-data.json) and [source credits and changes](../docs/diverse.md) describe the private inputs. The final text-classifier pool included 150,815 rows. It contained 104,011 from Desai et al., 24,995 from Ko et al., 14,217 from NeuroDivBench and 7,592 from Stanford AlpacaEval. These are 92,358 distinct normalized responses. Repetitions, short classifications and multiple versions on the same task are not independent prompts. The original 465 Mer records and all three fresh test publishers were held out.

* The mixed linear models used character sequences or word and punctuation unigrams and bigrams. The loss considered only represented families within each training task and balanced publishers, tasks, families and versions. Every evaluation still compared all five candidates. A character model trained only on complete-family sources was a control. It scored 30.11% on Mer versus 23.23% for mixed character training, so simply increasing the text volume did not reliably help.
* The neural update continued the original private source adapters. Three passes each used 584 matched AlpacaEval instructions and 584 MAABench seeds, five families per seed. Versions rotated where available. The neural model received 17,520 training presentations, including repeats. The pretrained backbone stayed frozen. No scores were used for epoch selection. Neural input was limited to 192 tokens. Other models used the full visible answer.
* Fusion fit nonnegative shared coefficients on 1,100 development answers. A separate 1,100 calibration answers determined thresholds. The shared weights on standardized evidence were 1.026 character, 0.913 word, 0.145 formatting, 0.822 clipped neural and zero raw neural. The formatting control reached 160 iterations without convergence. It was retained unchanged. The other linear fits converged. Removing both neural features yielded 32.47% on Mer. The new neural component has no demonstrated general advantage.
* An independent review checked the split design, matched losses, primary weighting, bootstrap and aggregate arithmetic. A second pass checked token inputs, inherited training and validation, and short generic repeats. No detected long exact or 192-token training match explained the gains. These checks cannot rule out paraphrases, hidden upstream contamination or identical seed text behind different publisher IDs. PyTorch used seed 42, while order and bootstrap used 71291. The run's seed field records only the latter. The original smoke audit remains a failed historical completion check.
* All computations ran locally. The 106-test suite passed. The lab was tested in both modes with a synthetic answer. AI assistance covered programming, source selection, reviews and writing. Incremental service spending was zero. There was no cloud job, API charge, personal data submission or autonomous tuning on test outcomes.

## What to do with this evidence

Retain the word-only baseline and the earlier document model. Prioritize more matched Claude and Gemini versions on everyday tasks, independent publishers covering all five families and outside systems, and a fresh comparison of word evidence versus fusion. Evaluate under equal retention and report per-family misses. Treat very short, repeated or tightly constrained answers as weak evidence. Preserve these results as exposed diagnostics going forward.
