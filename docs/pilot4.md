# Reproduce Pilot 4

Run from the MIRA root in the pinned Windows environment described in [README](../README.md). Scope is private development research. Do not redistribute models, outputs or checkpoints. The collection uses the same eight Q4_K_M files in the [catalogue](../catalogue/pilot4.json). The first five retain the [existing licensing notes](../reports/pilot2-models.md). For the three additions consult the Apache-2.0 upstream cards and corresponding official GGUF repositories.

| Label | Card | Artifact |
|---|---|---|
| Qwen1500 | [General 1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) | [Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) |
| Coder1500 | [Coder 1.5B](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct) | [Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF) |
| Granite2B | [Granite 3.3 2B](https://huggingface.co/ibm-granite/granite-3.3-2b-instruct) | [Q4_K_M](https://huggingface.co/ibm-granite/granite-3.3-2b-instruct-GGUF) |

The three additions test a larger matched pair and a fourth family. Parameter count alone cannot establish superior capability. We used authenticated loopback, the pinned llama.cpp build, Vulkan1 on RTX 4050 Laptop and a CPU control. No cloud account or external inference. A different runtime, GPU number, input file bytes or sampling policy requires its own versioned lock. File digests use on-disk bytes. Preserve original line endings. For a fresh study, use a separate clean directory. Never overwrite this collection.

## Commands

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip check
& $py -m unittest discover -s tests
# On a clean checkout only, download the pinned runtime, weights and encoder
& $py -m mira.pilot2.assets
& $py -m mira.pilot3.encoder
& $py -m mira.pilot4.assets
# Missing batches only. The original batches are immutable
& $py -m mira.pilot4.collect
& $py -m mira.pilot4.collect --cpu
& $py -m mira.pilot4.read
# Create the private archive once
& $py -m mira.pilot4.package
& $py -m mira.pilot4.train
# Supply only the directory name printed by training
$run = "p4-1797273117265719500"
& $py -m mira.pilot4.evaluate $run
# For the study's two saved fits or replace both names with fresh run IDs
& $py -m mira.pilot4.export $run p4-1797273167106714600
& $py -m mira.pilot4.tables
& $py -m mira.pilot4.quality
& $py -m mira.pilot4.followup
```

For existing data begin with read. Use the run name in the report to replay without fitting. Each new train command allocates a fresh folder. Evaluation checks input hashes, saved artifact hashes, full trajectories and regenerated metrics when repeated. The retrospective module reads the prior private Pilot 3 records and writes only reports/pilot4-retrospect.json. The previous study is not needed to fit Pilot 4.

## Evidence and interpretation

* The [lock](../research/pilot4-protocol.md) defines the splits, budgets, gates and contrasts. The generator has 16 panels with new problem roots and shared treatment patterns. A asks the base question. B adds a loop requirement, swaps algorithm labels, changes a boundary case, increases numeric size, introduces a distractor, requires JSON, rewords an equivalent question or requests review. Difficulty is a manipulation of size. It does not imply a measured rise in difficulty on each problem.
* The private data folder uses source-environment-panel filenames and nested lists of attempts. Identifiers give source, panel, category, draw, arm. A terminal answer must be nonempty, end normally, fit the context and preserve any shorter retry prefix. Only one recovery is allowed. Both attempts count toward token and physical-call costs. An invalid answer adds zero logits. A uniform tie goes to the lowest catalogue index. Inspect empty support before interpreting heavily censored cells. Attempt UUIDs identify calls. They are not independent runtime sessions.
* All features exclude model, prompt, seed, latency and stop fields. A shared redaction masks explicit identities and special markers in answer text. Keyed behaviour also consults the task and requested arm. Flag order is parsed, key match, compliance, jointly valid, below, above, off by one, distractor, then the [17 static Python indicators](../mira/pilot3/verify.py). Code match means signature only. A valid signature and compliant shape do not establish a correct implementation. Free-form numeric extraction can misread a response. No generated program is executed.
* Each outer fold fits only on valid native training answers. Character logistic uses case-sensitive 3–5 character TF-IDF with up to 8,000 features per view. The vectorizer itself coalesces repeated whitespace. Format replaces each word run by w. Collapsed additionally strips and standardizes whitespace. Punctuation removes word runs and whitespace. Normalized keeps NFKC lowercase word runs. Natural length is log character count. Logistic regularization uses alpha 1. The joint classifier concatenates raw, format and 25 flags. Frozen [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) uses the pinned Pilot 3 revision, attention-masked mean pooling, unit normalization and a 256-token encoder limit.
* The byte CNN embeds all UTF-8 bytes in 16 dimensions and applies 32 width-five filters, GELU and padding-masked mean and max pooling. The extra MLP uses 1,024 hashed 1–4 character features plus flags and 96 hidden units. Each trains for ten epochs with AdamW, step .003, dropout .25 and batches of 64. Report the logit average across seeds 17, 43 and 91 with the individual results retained. The designated fusion averages raw and format logits equally. Ensemble averages fusion, joint and encoder logits. All alternatives use the same question trajectories chosen by fusion.
* Routing estimates the mean logit advantage of each true side against the other from two development panels. Clip the bilateral average below zero and shrink halfway to its across-category mean. The fixed rule averages uniformly across pairs. Targeted selection weights each unordered pair by the product of the two current probabilities. A first use halves subsequent value. A second removes the category. Routing probabilities use development temperatures. Final probabilities for each checkpoint use separate calibration panels. Five equal-width bins define ECE. These are discriminative scores with correlated evidence. No guarantee of posterior correctness or sequential error control.
* Random uses twenty shared permutations per panel and can present either draw first. Fixed and targeted take draw one first. All present A before B. At 32 all see the same pool. Hard caps reserve a full pair before inspecting the next response. Realized tokens use each model's tokenizer and include input and retries. Matched response slots, physical attempts and native token cost are distinct quantities.
* Private replay.npz stores order arrays and fusion scores. The targeted decisions.json records the two leaders, all eight calibrated probabilities, next diagnostic if continuing, actions and accumulated cost for every scheduled checkpoint. Source is a retrospective scoring label only. Entries past acceptance describe offline replay. Missing-evidence masks across all sources are sensitivity checks that require knowledge unavailable to an online policy.
