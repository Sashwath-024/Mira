# Pilot 7 reproduction

This is an internal active study. The [collection lock](../research/pilot7-protocol.md) and [analysis supplement](../research/pilot7-analysis.md) define the experiment. Use the pinned Windows environment, the authenticated local llama.cpp build, RTX 4050 Laptop Vulkan1 and verified [Pilot 6 artifacts](pilot6.md). Keep weights, private batches and trained artifacts out of Git. Financial budget ₹0. No hosted inference or sealed data required.

## Sources and roles

The ten known deployments have unchanged order. TinyLlama and Danube are exposed development negatives only. Prior work supplies the frozen text classifier and a separate class reference from known development responses. Hashes are checked against the [Pilot 6 receipt](../reports/pilot6.json). Previous assessment predictions are used only for the replay consistency check and retrospective analysis.

New held configurations use the [pinned revisions and SHA-256 hashes](../mira/pilot7/assets.py). Scope is local benign research. No weights are bundled.

* [OLMo 2 1B Instruct](https://huggingface.co/allenai/OLMo-2-0425-1B-Instruct) and [official GGUF](https://huggingface.co/allenai/OLMo-2-0425-1B-Instruct-GGUF). Apache 2.0.
* [Falcon3 1B Instruct](https://huggingface.co/tiiuae/Falcon3-1B-Instruct) and [official GGUF](https://huggingface.co/tiiuae/Falcon3-1B-Instruct-GGUF). See the [Falcon terms](https://falconllm.tii.ae/falcon3/falcon-3-terms-and-conditions.html) and [acceptable use policy](https://falconllm.tii.ae/falcon3/falcon-3-acceptable-use-policy.html). Review separately before any external use.
* [SmolLM2 135M Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) and [bartowski GGUF](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF). Apache 2.0. This is a sibling challenge within a familiar family. The historical smoke study included a different representation of this underlying model.

## Execution

Use an isolated study directory for new data. On the original machine the immutable collection commands resume only missing complete batches. Never change a lock, discard an unfavourable panel or overwrite a record. A fresh study must also have the original frozen model, decisions, development data, retrospective inputs and verified source assets. Generation may vary between hardware and session schedules.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip check
& $py -m unittest discover -s tests
& $py -m mira.audit
& $py -m mira.pilot7.diagnose
& $py -m mira.pilot7.repair
& $py -m mira.pilot7.assets
& $py -m mira.pilot7.collect
# After an interruption use this instead of rerunning collect
# & $py -m mira.pilot7.resume
& $py -m mira.pilot7.data
& $py -m mira.pilot7.evaluate
& $py -m mira.pilot7.export
& $py -m mira.pilot7.transfer
# Once per verified dataset, local creation only
& $py -m mira.pilot7.package
# Separate checks requiring the private intake snapshots
& $py -m mira.frontier_intake_v2
& $py -m mira.frontier_arc
```

The audit checks membership, matched seeds, sampler, source identities, templates, session boundaries, hashes, prompt text and completion. The private index binds every answer file. Offline decision replay uses a single numerical thread, standard NumPy arrays with pickle disabled, and two independent run directories. Compare both receipts and the aggregate JSON. The archive contains the local study records, repair control, protocols and audit materials. It excludes weights and the separate ingestion stream. Package creation refuses replacement and performs readback checks without extraction. The [intake receipts](../reports/frontier-pilot7.md) identify public sample ranges. No public sample participates in classifier scoring.

The initial collection reached a pending weight download after 269 batches. Python reloaded the four instructions as a list while the builder used a tuple. Commit 4a3bbb5 compares the entire manifest after a JSON round trip and reuses the unmodified collector. The serialized lock was identical. No completed answer was regenerated.
