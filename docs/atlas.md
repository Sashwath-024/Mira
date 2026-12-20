# MIRA Family Lab

For private, noncommercial research on this machine. Double-click [Start MIRA Family Lab.cmd](../Start%20MIRA%20Family%20Lab.cmd). The original [four-label application](single.md) remains available separately.

1. Paste one nonprivate English reply. Leave the user message, app interface and model selector out of the box. Keep paragraph breaks, punctuation and code formatting. The study used roughly 80–240 words of English prose. Short chat answers, code, translations and edited text fall outside that setting.
2. Choose **Compare locally**. The first comparison loads a GPU model. A family name means closest among five historical labels. Neural and character leaders appear separately so disagreement is visible.
3. If the lab says **Inconclusive**, at least one evidence check failed. This does not establish an unknown source. The **Copy optional prompt** button copies a writing task that you can try once in a fresh chat. After an inconclusive result the choice depends on the two closest candidate families. Each paste is scored independently.

The application makes no API requests and does not write pasted answers to disk. It uses only local model files. The optional button replaces the clipboard with the supplied prompt. Clear the box before the next answer. You do not need to provide account access or buy any service.

**Limitations** The closed candidate list is GPT, Claude, Gemini, Mistral and Llama. Unknown models, edited answers and human writing can pass both filters. A label cannot identify a checkpoint, subscription plan, account or person. Do not use this for decisions about people. Read the [results](../reports/atlas.md) before interpreting rankings.

## Local verification

In the existing MIRA checkout, the CPU interpreter remains the default. Only training, neural scoring and the private lab opt into the isolated GPU build. The launch script uses the current local model receipt. Data and weights are deliberately absent from Git.

```powershell
$py = ".\.venv\Scripts\python.exe"
$run = (Get-Content -Raw reports/atlas.json | ConvertFrom-Json).run
& $py -m unittest discover -s tests
& $py -m pip check
& $py -m mira.atlas.audit
& $py -m mira.atlas.evaluate $run
& $py -m mira.atlas.report
& $py -m mira.atlas.check
```

Evaluation rebuilds the validation-only combiner and thresholds from the archived scores and compares the result to the saved report. The check command repeats the separate publisher diagnostic on the GPU. For a slow full GPU prediction replay, run `& $py -m mira.atlas.infer $run`. The command compares arrays on this hardware. Reproduction across different GPUs or kernels may require a numerical tolerance.

## Rebuild notes

Use a fresh isolated working copy to protect the recorded study. Read the [design](../research/atlas.md) and [active addendum](../research/atlas-followup.md). Reuse the project's pinned CPU environment and verified SmolLM2-135M-Instruct assets. We used Python 3.15.3, Transformers 5.27.1 and the Windows PyTorch 2.15.0+cu132 wheel for CPython 3.15 from [PyTorch](https://download.pytorch.org/whl/cu132/torch/), installed with no dependencies into data/atlas-gpu. Its SHA-256 is `b2742d796bff9fd69e3153955852af56d1c6b0ff75d24a47f710ac1dbc4a5b47`. The normal CPU build is untouched. Hub kernels and remote model code are disabled. Training and neural inference used the laptop RTX 4050 with 6 GB VRAM. No cloud runtime is needed.

The inputs include the verified single v1 data, the two previously assessed MAABench test files and the ID and domain files fetched by `mira.atlas.intake`. For a new build, run the atlas modules data, audit and train in that order. Pass the training run name to features, infer and evaluate, then use report. Run-specific receipts are immutable. Do not replace the current results with results from another training run. All raw and fitted files must remain private to this noncommercial study.

## Data and credit

Ko et al., [MAABench](https://huggingface.co/datasets/ming9999/maabench), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The lab uses locally trained adapters and classifiers derived from the designated training and validation files. We masked model markers, sampled paired English examples, tokenized text and retained aggregate performance. See [MAABench receipts](../mira/atlas/intake.py) and [external controls](../reports/single.md) for input details. This is an independent implementation inspired by [ATLAS](https://github.com/komseok0109/ATLAS).
