# Neural Lab reproduction

Use the prepared local environment from the repository root. The [report](../reports/neural944.md) covers limitations and counts. Source commands require public HTTPS access, no accounts or paid APIs. All subsequent fitting and inference are offline. These are development runs only. Never use downloaded code, weights or pickle. Preserve the previous prepared 932 panels and pinned survey cache in data/work935. Commands using existing artifacts verify results rather than replacing them.

## Locks

[944 design](../research/neural944.md) · [Controls](../research/neural944-controls.md) · [Additional validation](../research/validation944.md) · [Pi replay](../research/pi945.md) · [Controlled tasks](../research/structured946.md) · [Rejection](../research/rejection947.md) · [Stress](../research/rejection948.md)

## Procedure

Run the following from PowerShell. The first four commands read bounded, pinned public files. Network failures may require replay. Only local compressed numeric features, prefix fingerprints, control identifiers and model parameters are retained under the ignored runs/unified-931 directory. Neither individual features nor weights should be shared. Raw replies and traces are never archived by this pipeline.

```powershell
.\.venv\Scripts\python.exe -m mira.unified.intake944
.\.venv\Scripts\python.exe -m mira.unified.validate944
.\.venv\Scripts\python.exe -m mira.unified.benchmark944
.\.venv\Scripts\python.exe -m mira.unified.pi945 collect
.\.venv\Scripts\python.exe -m mira.unified.evaluate944
.\.venv\Scripts\python.exe -m mira.unified.pi945 evaluate
.\.venv\Scripts\python.exe -m mira.unified.structured946
.\.venv\Scripts\python.exe -m mira.unified.reject947
.\.venv\Scripts\python.exe -m mira.unified.stress948
.\.venv\Scripts\python.exe -m mira.unified.neural_lab
```

## Source credits and transformations

[944 source inventory](../reports/sources944.json) records dataset owner and slug, pinned revision, declared license, size, blob digest, split, candidate count before secondary validation and network failure flag. [945 inventory](../reports/sources945.json) uses the earlier-file indicator in place of split. Resolve each public dataset at https://huggingface.co/datasets/ followed by its owner and slug. Source declarations include MIT, Apache-2.0 and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credits include [Trace Commons](https://huggingface.co/datasets/WaynnEugene/agent-traces), [Julien Chaumond](https://huggingface.co/datasets/julien-c/pi-sessions), [Thomas Mustier](https://huggingface.co/thomasmustier/datasets), [AlinCiocan](https://huggingface.co/datasets/AlinCiocan/fable-5-claude-code-traces), [armand0e](https://huggingface.co/datasets/armand0e/claude-fable-5-claude-code), [alvarobartt](https://huggingface.co/datasets/alvarobartt/hf-mem-traces) and the listed research reproduction authors. Earlier sources and processing are credited in [932](../reports/transfer.md), [935](../reports/work935.md) and [942](../reports/verification942.md). Prior files are included in the totals. Alternate open-model benchmark files from pngwn supplied no usable rows. The WebArena-Pro candidate lacked a clear training grant. Robotics, personal chat exports without exact versions, and mixed-license compilations were not used.

Check [intake counts](../reports/intake944.json) and [revalidation](../reports/validated944.json). Exclude incomplete and mixed outputs, remove reasoning and mask identifiers. One linked tier uses the existing mask and must also remain unchanged under the common cleaner. Deduplicate normalized prefixes. Repeated training examples within historical panels remain possible. Different wrappers, near duplicates and authors using different accounts can confound results. Source hash validation cannot authenticate the backend. Older names are controls, with no claim that all aliases are distinct. The exposed 942 replay contains recorded configurations only. The final test remains sealed.

## Model

Three signed 2,048-bin normalized hashing views cover word, character and abstract formatting n-grams, plus 54 explicit style statistics. The training split alone determines style scaling. A 96-unit language branch and 32-unit style branch feed a 64-dimensional representation with a 20-class version head and an auxiliary three-family head. Weighted cross-entropy plus 0.3 times the family loss, AdamW, 18 epochs, three fixed seeds on CPU. Average logits for inference. Report family by summed probabilities, separately count auxiliary head predictions. Use per-class and panel weights. A linear control shares the same features and weights. The final binary screen uses masked features with the same style scaling. Its training and calibration use a separate set of projects from the main network. The Pi development split is not a production guarantee.

The original 931 model is a forced comparator only unless its confidence is explicitly calibrated in 947. Where the controlled JSON reuses fields named older and session_mean, interpret these as outside the target list and grouped by prompt, respectively. The 945 project and 948 version exclusions are separate diagnostic fits. The UI uses the single fixed screen in reject947.npz. Do not treat its forced guess as a verified label.

AI-assisted implementation, analysis and independent agent review. No new dependencies or subscriptions. Local private artifacts total approximately 16.3 MB. Do not redistribute source material or private models without separate rights review.
