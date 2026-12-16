# Pilot 6 reproduction notes

Use the MIRA root and original pinned Windows environment. [Pilot 4](pilot4.md) supplies the first eight deployments, [Pilot 5](pilot5.md) the previously held-out Coder7B, and the [Pilot 6 protocol](../research/pilot6-protocol.md) the new allocation. Historical datasets and trained models are separate. No old answers enter Pilot 6 fits. Keep all data and runs private.

## Provenance

The [general 7B card](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) and [official quantization](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF) provide the general counterpart to [Coder7B](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF). Verify both general-model shards. The holdouts are [TinyLlama Chat](https://huggingface.co/TinyLlama/TinyLlama-1.1B-Chat-v1.0) through [TheBloke](https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF) and [Danube3](https://huggingface.co/h2oai/h2o-danube3-500m-chat) through [bartowski](https://huggingface.co/bartowski/h2o-danube3-500m-chat-GGUF). The new cards list Apache-2.0. File pins are recorded in [assets.py](../mira/pilot6/assets.py) and [danube.py](../mira/pilot6/danube.py). Source labels name the particular artifacts. The two new model lines may share ancestry with familiar architectures. No identity is inferred from model self-reports.

[BAAI BGE-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) is a frozen MIT encoder with verified LFS and Git blob pins. [GGUF 0.19.0](https://pypi.org/project/gguf/0.19.0/) is a separate MIT reader. The bridge imports its checked pure Python wheel from data/pilot6-reader/gguf-0.19.0-py3-none-any.whl without extracting it. The wheel hash is in [bridge.py](../mira/pilot6/bridge.py). Only local reader and dequantization functions are used. No network utilities, custom model code or pickle weights are loaded.

## Commands

Use a separate clean directory for a new collection. Preserve the locked bytes. Reuse saved complete batches only after checking the manifest. Input versions are checked by Git and SHA-256. The authenticated llama.cpp runtime checks Vulkan1 on the RTX 4050 Laptop GPU. Python requires the isolated project environment. A different host or provider needs its own data version.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip check
& $py -m unittest discover -s tests
& $py -m mira.audit
# Downloads for a fresh study after preparing the prior source artifacts
& $py -m mira.pilot6.assets
& $py -m mira.pilot6.danube
& $py -m mira.pilot6.bge
# Collection and separate bridge, after placing the hash-verified reader wheel
& $py -m mira.pilot6.collect 0 1 2 3 4 5 6 7 8
& $py -m mira.pilot6.collect 11
& $py -m mira.pilot6.collect 9
& $py -m mira.pilot6.collect 10
& $py -m mira.pilot6.bridge
& $py -m mira.pilot6.data
& $py -m mira.pilot6.retrospect
& $py -m mira.pilot6.evaluate
& $py -m mira.pilot6.evaluate
# Set $a and $b to the two run directory names printed by evaluate
& $py -m mira.pilot6.export $a $b
& $py -m mira.pilot6.sensitivity
& $py -m mira.pilot6.package
```

The offline retrospective needs Pilot 5 evidence. The older smoke audit's failed historical gate remains intact. A new fit writes its own directory. Export verifies all saved prediction grids, the primary test, all artifact hashes and the repeated results. Preserve prior outputs. Repeating with new run identifiers requires a clean output tree. The archive command refuses replacement and verifies every entry without extraction. Recovery helpers addressed machine-specific interrupted downloads. The resume map applies only to that original transfer. Use finish with the relevant source name for an interrupted range fetch on a new installation. Check the final full SHA-256 before loading. The external frontier sample is independently versioned and excluded even from the archive.

## Methods frozen before scoring

* The schedule has 72 independent panel identifiers, each a single project-like setting with 10 prompts. The 40 blind panels cross known and unknown labels. The ten known targets also have seen instruction panels and matched perturbations. All variants and draws within a panel are dependent. Operational independence comes from fresh process launches at assessment and distinct sampled tasks. Generic task forms recur. No claim of independent domains or time replication.
* Use only redacted responses at inference plus diagnostic categories known to the question policy. TF-IDF character 3–5 grams, maximum 8,000 terms, logistic alpha 1. Invalid answers have zero logits and no training weight. Keep costs and source labels outside features. The sparse intercept remains for short valid texts without recognized grams. Low-index argmax breaks ties.
* For each of the ten probe types and each pair, estimate true-side mean logit differences on the two development instructions. Half the distance between the two side means is the separation. Shrink the per-type midpoint using half its value and a quarter of the global pair mean. Divide the minimum positive separation by one plus cross-instruction drift in midpoint and separation. Map this utility to reliability between .25 and 1 using a .4 scale. Estimate absolute probe correlations using true-label residuals centered within each source and environment. Downweight repeated evidence using the reciprocal of one plus the sum of these correlations with active probes.
* Fixed uses the first eight slots. Global ranks by mean pair separation. Adaptive weights separation by the product of current candidate probabilities. Challenge targets the current leader against alternatives, with 80% weight on normalized rival probabilities and 20% spread uniformly across rivals. All adaptive orders start with the same four prompts. Routing uses softmax of scores divided by two. For each new answer recompute previous weights, clip centered margins to ±2, normalize pair totals with a .5 ridge and average the resulting comparisons per candidate. This is a heuristic score. It is neither a sequential likelihood ratio nor an anytime-valid hypothesis test.
* Weighted uses fixed order and challenger aggregation. Selected_raw uses challenge order with ordinary sums. BGE uses normalized CLS embeddings with at most 512 tokens followed by logistic regression. The independent set model uses 1,024 character hashes and 23 observable response statistics, a 64-dimensional projection, four heads and learned pooling with random evidence masking. Three seeds (17, 43, 91), AdamW .0015, 22 epochs, 64 sets per batch. Contrastive loss has weight .15, temperature .15 and approximately double denominator weight on same-family negatives. Reliable attention adds log development reliability before pooling. The fixed hybrid averages sparse, attention and BGE logits. The challenge hybrid averages reconsidered, reliability-weighted attention and BGE scores on chosen answers. Learned networks train on full ten-answer sets with random masks. No historical objective keys or unknown labels are inputs.
* Temperatures minimize NLL on two known calibration environments over the same eight panels using a positive grid from .125 to 64. Average full panel scores across 2, 4 or 8 panels for 16, 32 and 64 responses. Only 20, 10 and 5 groups remain. Five equal-width confidence bins define ECE. Count .90-or-higher predictions as high confidence. The stop rule requires a persistent leader from four to eight. The veto also requires agreement with alternative pooling and attention on the same order, and no leader reversal upon removing any single chosen question. Otherwise abstain at eight.
* Energy is negative temperature times logsumexp of scaled scores. Distance is the smallest mean squared distance from valid TF-IDF observations to a known centroid, shared for methods on a given order. Both thresholds use the higher empirical 90th percentile on the known calibration grid. Confidence cutoff is .90. Conformal includes labels with one minus unscaled probability at or below that class's eighth ordered score on eight base calibration observations. Return a decision only for singleton sets. Under shift nominal 80% coverage is not guaranteed. AUROC uses higher scores for unknown evidence. No unknown examples influence any threshold.
* The Smol360 bridge matches greedy CPU prompts by exact token IDs, all four conditions on the same forty questions. The FP32 calculation starts from the original lower-precision saved tensors. Symmetric eight-bit rounding is simulated on non-head linear weights. The GGUF reader dequantizes each tensor and inverts the rotary Q/K permutation. The same artifact can yield different text because kernels, intermediate precision and token decoding differ. This is a single-source runtime diagnostic. No unknown or framework-general certification.
