# Reproduce MIRA pilot 3

Use the Windows environment in README and the [five source artifacts](../reports/pilot2-models.md). Keep the MIRA working directory as the root. The original models retain their prior private research scope, Apache 2.0 or Liquid LFM 1.0 as specified in catalogue/pilot2.json. This is a development experiment on quantized deployments. No Arena interactions, external model calls, model publication or paid service. No downloaded Python or arbitrary generated code is executed. Files in data/ and runs/ are private.

## Commands

The assets commands may need network on a clean checkout. The frozen [all-MiniLM-L6-v2 encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) is Apache-2.0. The encoder manifest in configs/pilot3.json records the revision, upstream safetensors digest and pinned ancillary file checksums. Loading is offline with no remote code. Classifier training used CPU. Collection used the RTX 4050 Laptop GPU with Vulkan1 through the pinned, authenticated, loopback-only llama.cpp runtime. It requires permission to use localhost. The sandbox blocked it in earlier work. Use the same GPU numbering or record a new runtime and dataset version. The local model process is stopped after each deployment.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip check
& $py -m unittest discover -s tests
& $py -m mira.pilot2.assets
& $py -m mira.pilot3.encoder
& $py -m mira.pilot3.collect
& $py -m mira.pilot3.evidence
& $py -m mira.pilot3.package
& $py -m mira.pilot3.train
```

Use the directory name printed by training as the argument below. The example identifies the original fit.

```powershell
$run = "pilot3-1797267015831797600"
& $py -m mira.pilot3.evaluate $run
& $py -m mira.pilot3.trace $run
```

Collection resumes completed attempts by verifying the lock and not replacing existing records. On a clean checkout, new timestamps and session IDs change the record digest. The GPU backend may introduce numerical differences. Never mix multiple source stacks. The collector uses the existing server helper, which imports public Pilot 2 configuration but does not read final evidence. Hashes cover the frozen generator and collector. The working run directory retains the audit, tokenizer-independent task indices, classifier scores, MiniLM matrix, CNN weights and rollout traces. Each outer fold trains a fresh sparse model in memory. Only its scores are retained. Evaluation reruns verify stored score arrays. The trace check reconstructs every held-out trajectory and confirms calibrated scores and confusion matrices. No calibration fold is fitted as training data for its corresponding outer model.

Optional commands `python -m mira.pilot3.lengths` and `python -m mira.pilot3.sensitivity` regenerate the exploratory files under reports/. The first requires the original private Pilot 2 collection. The chart command `python -m mira.pilot3.chart` uses reports/pilot3.json, the reviewed copy of results.json, to recreate the SVG and tidy CSV. Use a separate directory for modified studies.

## Reading the results

* The collection archive contains its own manifest, design and source record. Filenames encode zero-based source, panel, intervention, arm and generation allowance. Read only text as the answer. Every code string is untrusted. No redistribution.
* Class order is Smol360, Qwen500, Coder500, LFM350, LFM700. The JSON field policies → random, fixed or adaptive → methods → model → call count holds accuracy, 95% descriptive interval, panel scores, macro F1, source recalls, confusion, calibrated and raw metrics. Rows are actual classes. Columns are predicted. Fractional confusion counts reflect averaging random orders. For random ordering, raw bin counts include all 20 replicates of each episode. The 16-call scores represent 50 distinct decisions even though there are 1,000 repeated terminal states.
* Method keys: char for character TF-IDF, ordered for two objective vectors, objective for the transition extension, structure for the code-only channel, behaviour for transitions plus syntax, combined for early fusion with text, encoder for frozen MiniLM, cnn17/43/91 for three scratch fits, cnn_mean for mean scores and fusion for late equal-weight pooling of char, behaviour and encoder. Structure-only on non-code tasks returns uniform logits, with first-label ties. Use diagnostics → structure → code for its actual applicability.
* Audit fields are indexed by intervention and optionally source. Correct refers to a parsed key hit for numerical/logical tasks and signature only for code. Compliant checks the output rule. Valid combines both. Counts of changed answers only have meaning when answers were parsed. Coding output has no semantic correctness grade. A and B are each scored once per panel and source. Review B includes the original response. All other calls are independent sessions.
* No agent had access to sealed evaluation material. No autonomous optimization was run. The original design commit is b0e30b8, trainer e577ab9 and evaluation 135cb6b. The evaluation added generated-token accounting in the audit loader, outside the model inputs. See the [protocol](../research/pilot3-protocol.md) and [report](../reports/pilot3.md) for limitations.
