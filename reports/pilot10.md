# MIRA 10 • Shorter interviews and two new open checkpoints

18–19 December 2026 IST. Private research preview. **Use four questions for a preliminary ranking and eight when the source might be unfamiliar.** The separate twelve-way lab always picks a candidate. No hosted product is verified.

[How to run it](../docs/pilot10.md) · [Protocol](../research/pilot10-protocol.md) · [Second-day lock](../research/pilot10-repeat.md) · [Day one](pilot10.json) · [Day two](pilot10-repeat.json)

## Four questions helped, with a tradeoff

We reused the trained Pilot 8 verifier. It compares an answer with two independently sampled replies per candidate to the same question. To choose questions we split 16 development panels into four folds, trained a temporary verifier on three and measured single-question identification on the remaining fold. We repeated for each fold and sorted the results. The [locked order](pilot10-ranking.json) begins with constrained naming, arithmetic, list-making and short writing. The remaining questions cover logic, structured records, programming and repair. Temporary models never produced the reported test rankings.

Each day used fresh replies to the same 32 panels from ten known configurations and two previously exposed outliers. For each source and panel each order sees the same underlying answers. These results measure sampling and session repeatability for this bank. They cannot establish generalization to new prompts, products or unknown families.

| Replies | Shuffled day 1 | Ranked day 1 | Adaptive day 1 | Shuffled day 2 | Ranked day 2 | Adaptive day 2 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 173 | 172 | 172 | 185 | 170 | 170 |
| 2 | 223 | 236 | 218 | 224 | 228 | 204 |
| 3 | 252 | 269 | 245 | 248 | 268 | 236 |
| 4 | 267 | **284** | 265 | 269 | **291** | 263 |
| 8 | 304 | 304 | 304 | 310 | 310 | 310 |

All entries count correct first choices out of 320 known episodes before rejection. Four ranked questions reached 88.75% and 90.94%, versus 83.44% and 84.06% shuffled. Mean input plus output tokens fell from 413 to 364 and from 410 to 377. The adaptive policy emphasized likely candidate pairs after the first answer but failed to beat the fixed ranking. There was no one-answer gain.

The primary paired gains were 5.31 percentage points (95% interval 1.25–9.38, p=.0222) and 6.88 points (2.81–11.25, p=.00339). We used exact two-sided sign flips under exchangeability and 10,000 paired bootstrap draws of whole panels. Results are conditional on the reused bank, not independent replications across template families. The first run passed the prespecified checks. On the repeat Coder1500 lost 3/32 cases relative to shuffled, beyond the two-case tolerance. Keep this experimental.

## When MIRA should decline

We separately set the acceptance threshold for each order and budget using only the original 120 calibration cases. The same thresholds were reused on day two.

| Ranked replies | Known accepted | Correct among accepts | Correct of all known after rejection | Unfamiliar falsely accepted |
|---|---:|---:|---:|---:|
| Day 1, four | 301/320 | 273/301 | 273/320 | 33/64 |
| Day 2, four | 302/320 | 285/302 | 285/320 | 36/64 |
| Day 1, eight | 268/320 | 265/268 | 265/320 | 4/64 |
| Day 2, eight | 275/320 | 274/275 | 274/320 | 4/64 |

All eight-question false accepts came from Sailor (4/32 on each date). Phi had zero. These are two familiar stress configurations. A new family could behave differently. Stopping at four is especially risky for unknown models.

## Two additional local model configurations

The [OpenAI gpt-oss-20b model](https://huggingface.co/openai/gpt-oss-20b) was run from [ggml-org MXFP4](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF) with medium reasoning on this machine. [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) was run in non-thinking text mode via [unsloth Q4_K_M](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF). These Apache 2.0 open-weight deployments have local hashes, template and runtime evidence. They are distinct from hosted aliases. No inference was purchased or sent to a third party. The [Qwen extension](../research/pilot10-qwen.md) was locked separately. These checkpoints form a feasibility cohort, without claiming they represent every frontier system.

Each addition got two reference draws and an independent query across the first 16 panels with the four ranked prompts. A fresh query on the next day used the original references. Each role used a separate process. All 256 study slots per addition completed across both days. Four disposable arithmetic checks were separate. We retained visible text only. Token counters include the internal generation cost. Model IDs, time, token counts and internal reasoning are excluded from prediction.

| Candidate bank | Four-question exact accuracy | Original ten correct | OSS20B | Qwen35-4B |
|---|---:|---:|---:|---:|
| Original ten on day-one subset | 146/160 | 146/160 | – | – |
| [With OpenAI](pilot10-open.json) | 161/176 | 145/160 | 16/16 | – |
| [With Qwen](pilot10-qwen.json) | 158/176 | 144/160 | – | 14/16 |
| [Both on day one](pilot10-both.json) | 175/192 (91.1%) | 144/160 | 16/16 | 15/16 |
| [Both on day two](pilot10-repeat.json) | 178/192 (92.7%) | 146/160 | 16/16 | 16/16 |

Every decision in this comparison is forced. Unknown rejection has not been calibrated for twelve candidates. Day-one Phi replies were assigned to OSS20B twice and Qwen35-4B four times. On day two nine of sixteen Phi episodes went to Qwen35-4B. Sixteen question sets per model repeated on two days are weak evidence for broad deployment. No accuracy for ChatGPT, hosted Gemini or Claude follows.

## Verification

The local collection yielded 3,060/3,072 valid slots on day one and 3,057/3,072 on day two. Invalid slots provided no text evidence. No losses were replaced. There were 6,656 scheduled study replies including additions, plus four smoke calls. Score replay agreed, ten-candidate feature parity passed and an independent AI reviewer checked aggregate outcomes. AI assistance covered implementation, testing and writing. Service spend ₹0. No sealed access or automatic optimization. Prior launchers remain unchanged.

Next, prioritize new question templates and an independently enrolled bank, per-candidate rejection with unseen families, and hosted snapshot access with explicit permissions and no-charge limits. The [frontier plan](../docs/frontier-plan.md) gives the criteria. Failure to access a provider does not count as a correct rejection.
