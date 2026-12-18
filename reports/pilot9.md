# MIRA 9 • When to decline a match

18 December 2026. Private research preview. ₹0 service spend, no hosted generations, sealed access or publication. [Protocol](../research/pilot9-protocol.md) · [All counts](pilot9.json) · [Earlier trials replayed](pilot9-retrospective.json) · [Public intake](pilot9-frontier.json)

## How MIRA learns

A milestone is one round of research. We set the question, lock the rules, run the trial and keep the results even if the idea fails. MIRA learns to identify a writer among known AI systems. It does not retrain the chatbots.

In Pilot 8 we saved two replies per candidate per question. We collected an independent third reply with a known origin. The training software compared each third reply to ten candidates and marked the actual source as the positive example. It learned numerical weights for similarities in characters, punctuation, formatting, lengths, basic task requirements and whether many models gave the same answer. This logistic regression is the verifier. A separate model learned from short text patterns. The verifier worked better alone.

Pilot 9 kept those weights fixed. We used 120 separate known calibration examples to set a cutoff for saying “unknown.” We then tested fresh answers with the labels hidden from the classifier. This isolates rejection from changes in ranking. We reused the 32 existing eight-question sets. Results are conditional on this bank.

## Results

| Replies | Raw known correct / 320 | Old false accepts / 64 | New false accepts / 64 | New known accepted / 320 | Correct among new accepts |
|---|---:|---:|---:|---:|---:|
| 1 | 183 | 51 | 53 | 279 | 169 |
| 2 | 223 | 52 | 51 | 287 | 209 |
| 4 | 263 | 51 | 39 | 303 | 257 |
| 8 | 306 | 28 | 4 | 272 | 269 |

At eight, raw top-one accuracy was **95.6%** and family accuracy 98.1%. The proposed rule uses the highest mean verifier score. The original checks text similarity. Both accepted 109/120 calibration cases. Old known coverage was 278/320, new coverage 272/320. Both correctly accepted 269/320. New accuracy given a known acceptance was 269/272 (98.9%). A confidence gap alone accepted 22/64 unfamiliar cases. Adding one quarter standardized cosine to the ranking yielded 307/320 but only 268 correct accepts. One additional raw hit is weak evidence for changing the ranker.

False acceptance fell 37.5 points (95% paired panel bootstrap interval 28.1–45.3, exact two-sided paired sign flip p = 2.38 × 10⁻⁷). Sailor stayed at 3/32. Phi fell from 25/32 to 1/32. All the net gain came from Phi. Repeated prompts, one process per source and just two holdouts preclude generalizing that interval to all unfamiliar models. Known Smol360 coverage improved from 10 to 20 of 32 but fell one short of the required 21. **No promotion.**

The earlier-data sensitivity check reduced unfamiliar accepts from 43 to 30 of 160 on original Pilot 8 and from 39 to 24 on shifted replies. Shifted known coverage fell from 257 to 237 of 320, correct accepts from 240 to 230. These exploratory results are separate from the prospective comparison.

## Trying the tool

Double-click **Start MIRA 9.cmd** in the project folder. Follow the [eight-question guide](../docs/pilot8.md). The original shortlist stays visible. At the end the extra dialog flags a decline from either check. Treat a decline as unknown. The combined display policy is exploratory and more conservative than the standalone measured rule. Intersecting the recorded masks gave 243 known accepts, 241 correct, and 2 unfamiliar accepts out of 64. These are offline counts, not live product guarantees. Use Start MIRA.cmd for the original. Both tools support only the ten specified local checkpoints.

## Provenance and reproducibility

The new holdouts are [Sailor2 1B Chat](https://huggingface.co/sail/Sailor2-1B-Chat), related to Qwen, and [Phi-3.5 Mini](https://huggingface.co/microsoft/Phi-3.5-mini-instruct), through [Sailor GGUF](https://huggingface.co/bartowski/Sailor2-1B-Chat-GGUF) and [Phi GGUF](https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF). See [pins](../mira/pilot9/assets.py). They are rejection tests, not enrolled candidates. Two Phi startup attempts failed before generation due to GPU memory. [Reduced concurrency](../research/pilot9-phi.md) preserved context and sampling but introduces a runtime difference. 3,063/3,072 valid, nine limit stops, all strata passed. No loss-based replacement. A fresh draw at .8 temperature used the locked prior references. Two replays agreed. Independent AI review verified counts and inference. AI assistance covered implementation and analysis.

Run the modules with the existing project interpreter and original data. The completed collection skips existing files. Fresh acquisition requires the prior models and Pilot 8 receipts. For a new replication preconfigure Phi with two slots, 2048 context each, before starting it.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m mira.pilot9.evaluate
& $py -m mira.pilot9.history
& $py -m mira.pilot9.frontier
& $py -m mira.pilot9.desktop
```

## Frontier intake

Credit M. Kowalski with Claude, ChatGPT and Gemini, [AI Hallucination Research](https://huggingface.co/datasets/mahashu/ai-hallucination-trials), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We privately retained 450 Phase 15 run-log final answers across 15 shared ordered prompt sequences, 225 records per reported product. Only 324 distinct answer strings. We checked equality with the final turn and kept prompt hashes, index, date, product and publisher version labels. We excluded Phase 14 app matches including Claude and the partial Phase 16 sample. Matching prompt sequences do not guarantee identical intermediate replies. The viewer bytes are hashed, without an immutable revision binding. Neither the reported ChatGPT nor Gemini version is independently verified. Zero admissions to training or scoring. [HappyEval](https://huggingface.co/datasets/HappyEval/LLMEval-Reality_Check) also lists matched frontier outputs but a reuse license was not established. No paid fallback.

Next test should calibrate against candidate-specific variability, with independent days, fresh questions and additional unknown families. Require minimum source coverage before selecting a new cutoff. Keep the production and autonomous search gates closed.
