# MIRA Diversity Lab

[Start the local research lab](../Start%20MIRA%20Diversity%20Lab.cmd) on this computer. It uses the updated classifiers and NVIDIA GPU. The original Family Lab and One Reply remain separate.

1. Paste one nonprivate answer. Omit the user prompt, screenshots, speaker, model selector and hidden reasoning. Preserve visible formatting.
2. Choose **Combined model** to use the neural and text features together. Choose **Word model only** for the independent wording and punctuation baseline. The first call can take several seconds. The word classifier ranked highest on two exposed comparisons, but it accepted 845/884 unfamiliar Qwen answers on the tutoring test. Do not choose whichever result looks more plausible after seeing the answer.
3. A name indicates the strongest resemblance among GPT, Claude, Gemini, Mistral and Llama. It does not reveal a release, subscription, backend or human author. **Inconclusive** means at least one threshold failed. Unknown systems can still pass.
4. Use **Clear** to remove the answer. The lab sends no requests and writes no answer history. The 20-character display guard uses visible masked text after trimming whitespace.

The word, character and formatting models see the full answer. The neural component uses at most 192 tokens. Agreement between components is not a calibrated probability. See [cross-publisher results](../reports/diverse.md) and the [retention tables](../reports/diverse-tables.md) before interpreting output. Use only for private noncommercial research. Never use the lab for decisions about people.

## Replaying the comparison

From the project directory with the original private inputs, isolated GPU environment and checkpoints in place, use these commands. They do not contact a model service.

```powershell
$py = ".\.venv\Scripts\python.exe"
$run = (Get-Content -Raw reports/diverse.json | ConvertFrom-Json).run
& $py -m unittest discover -s tests
& $py -m pip check
& $py -m mira.diverse.audit
& $py -m mira.diverse.evaluate $run
& $py -m mira.diverse.sensitivity
& $py -m mira.diverse.tables
& $py -m mira.diverse.order
& $py -m mira.diverse.single
& $py -m mira.diverse.word_check
```

Evaluation replays accuracy and the clustered bootstrap from saved scores. The optional `mira.diverse.fusion` command with the same run name reconstructs text scores, the development combiner and calibration thresholds, and checks arrays for drift. The GPU inference command verifies and reuses existing completed chunks. A full fresh rebuild needs a separate copy with new run-specific paths, not a modification of any archived files.

Build order under mira.diverse was intake, extra, data, train, linear, infer, replay, fusion, evaluate, sensitivity, tables, order and single. Pass the run name to train-dependent commands linear, infer, replay, fusion and evaluate. The audit reads existing files independently. Use the [pinned parent environment](atlas.md) and the project’s verified PyArrow 26.0.1 reader. The order seed was 71291. The inherited GPU setup seeded PyTorch with 42. Original run metadata records only the order seed. All derivations remain private. Git contains no response text, original chat logs or model weights.

## Data credits and exclusions

The [source manifest](../reports/diverse-sources.json) and [additional manifest](../reports/diverse-extra.json) identify exact URLs, revisions, byte lengths and digests. We used final answer text and grouping keys, masked provider names, balanced groups, and retained evaluation failures. Licenses vary by source.

* Stanford [AlpacaEval](https://github.com/tatsu-lab/alpaca_eval/tree/cd543a149df89434d8a54582c0151c0b945c3d20/results), Li et al. Repository [Apache 2.0](https://github.com/tatsu-lab/alpaca_eval/blob/cd543a149df89434d8a54582c0151c0b945c3d20/LICENSE) and [benchmark card](https://huggingface.co/datasets/tatsu-lab/alpaca_eval) marked CC BY-NC 4.0. Use restricted to private noncommercial attribution research. Neither instruction following nor generation is trained. Never use these fitted models to claim benchmark task performance.
* Ko et al., [MAABench](https://huggingface.co/datasets/ming9999/maabench), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Use designated training and validation rows only for learning. Earlier assessment files remain outside fitting.
* Desai et al., [What AI Benchmarks Actually Measure](https://huggingface.co/datasets/madesai/what-ai-benchmarks-actually-measure), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Thirteen paired tasks. The medical QA projection repeated keys and was excluded. Earlier single-study items outside the fit split were blocked.
* [NeuroDivBench](https://huggingface.co/datasets/Lamir007/NeuroDivBench), Lamir007, marked MIT. We used only the released synthetic role-play response table for attribution. These outputs may contain stereotypes. No personal trait inference, real-patient classification, adversarial subsets or judging transcripts are used.
* Fresh publisher tests only. [Lorm Labs SENSUS 2.0](https://huggingface.co/datasets/Lorm-Labs/sensus-bench-2.0), CC BY 4.0, designated evaluation replies and grouping metadata only. Its canary is respected. [Polyarti](https://huggingface.co/datasets/polyarti/where-chatgpt-and-claude-disagree), CC BY-NC 4.0, paired recall replies. [Jakub Julis](https://github.com/jakubjulis/thesis-llm-benchmark), MIT, Slovak replies from the 2025 thesis round.
* Exposed replay only. [Julien Mer](https://github.com/julienmerconsulting/llm-determinism-bench), [MIT notice](../reports/single-external-source.json). The same original 465 replies stay out of training, validation and calibration.

Other candidates were screened for usable labels and provenance. We excluded data with only grades, unclear output reuse rights, gated access, or labels inferred from anonymous routing. Neither remote chat services nor personal screenshots were used.
