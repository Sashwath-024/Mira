# Reproduce Pilot 5

Use the existing isolated Windows environment in [README](../README.md) and pinned dependencies, [original eight targets](../catalogue/pilot4.json), [7B source](../mira/pilot5/large.py) and verified local [Smol360 tensors](../catalogue/local.json). The earlier [setup instructions](pilot4.md) cover runtime and weight verification. Only the private engineering bridge uses the original Smol checkpoint for fresh generations. It never reads smoke responses. The study used a local RTX 4050 Laptop GPU, Vulkan1, llama.cpp b13171 and local CPU fits. The eight slots use fresh contexts. The public weight fetch needs network on a clean rebuild. Local inference uses authenticated loopback. No hosted generation, private data upload or remote code. Keep generated artifacts and responses private and never execute them.

## Evidence chain

* Remediation lock 74833da. [Screen](../research/pilot5-repair.md) and [paired comparison](../reports/pilot5-remediation.md).
* Prospective main lock 9117da7. [Design](../research/pilot5-protocol.md) and [generator](../mira/pilot5/tasks.py). The source hashes reflect exact on-disk bytes. Preserve line endings. Live data under data/pilot5-v1 also stores the complete catalogue and each key and prompt. Digests are checked again before fitting. Changes require a separate study.
* CPU comparison implementation 6add3c0. Only Smol360, Transformers CPU, FP32 and symmetric simulated weight rounding on non-head linear layers, per output channel. Each mode uses the same eight-prompt batch and random seed per panel. We round to signed 8-bit levels then reconstruct floating-point weights. This does not measure INT8 throughput. Sampling uses independent implementation details from llama.cpp. The cross-framework comparison changes conversion, quantization, backend and sampler. The extra precision test holds the runtime fixed.
* Classifier and search code 71d0e5f. Device retry wrapper and export safeguards 32254ea and 92280af. A failed pre-launch enumeration stops before a generation. The retry wrapper pauses and repeats the unchanged identity check up to seven times. It does not substitute another device or repeat any saved answer. Search is a single-use command. Keep its ledger even if interrupted. Duplicate fits verify determinism on the same data.

## Commands

Work in a clean copy for a fresh study. Do not run search or package over an existing experiment. To repeat scoring on existing private data skip collection, receipts, search and package. Start at evaluate and supply the new printed folder names to large_test. The export command checks an existing report for drift and will refuse a different run identity. Use a separate clean output tree for new report pairs.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip check
& $py -m unittest discover -s tests
& $py -m mira.audit
& $py -m mira.pilot5.collect
& $py -m mira.pilot5.repair_report
& $py -m mira.pilot5.large
& $py -m mira.pilot5.resume
& $py -m mira.pilot5.bridge
& $py -m mira.pilot5.evidence
& $py -m mira.pilot5.search
& $py -m mira.pilot5.evaluate
& $py -m mira.pilot5.evaluate
& $py -m mira.pilot5.resume --large
& $py -m mira.pilot5.evidence --large
$a = "p5-1797342735437595500"
$b = "p5-1797342782288762900"
& $py -m mira.pilot5.large_test $a
& $py -m mira.pilot5.large_test $b
& $py -m mira.pilot5.diagnose $a
& $py -m mira.pilot5.export $a $b
& $py -m mira.pilot5.package
```

The exact same source files are needed to rebuild the historical receipt. The unknown collection may run concurrently with fitting after the known receipt. The search receives only the known quality decision and digest and loads only fit and development batches. It has no sealed input path. Unknown scoring requires a verified unknown grid, a complete development search and a matching classifier. The archive command creates a deterministic private ZIP from the fixed folder member lists, verifies every byte by digest and never extracts files. Each ordinary file name specifies the zero-based source, panel and condition. Array position gives the task. The two additional folders retain engineering replays and the separate CPU check.

## Analysis choices

* One panel is one unique filter and mapping composition applied to eight task forms. All forms share the same rule. Unique prompts and compositions are verified. Repeated primitives and reusable language mean that this tests compositional transfer within a single domain. Reuse of the same session for multiple fitting panels does not affect split separation. Panel-level uncertainty conditions on the fixed fitted models, source set and instruction. It does not reflect uncertainty from independently collecting another source catalogue.
* Neutral repeat control fits on base plus repeat. Augmented methods fit on base plus tight. The second neutral and tight draws share a seed. Training uses only usable responses. Missing slots have zero logits and masked attention. No timing, routing identifiers, templates or raw prompts enter text features. Shared redaction masks recognized names and special tokens. Keyed features use the intended task. All attempts are retained, independent of correctness. A zero vector would pick the lowest class in flat top-1. The main eight-response decisions all contained evidence.
* Full text uses case-preserving character 3–5 TF-IDF, maximum 8,000 features, logistic alpha 1. Normalized retains lowercased NFKC word runs separated by one space. Processed feeds that normalized output to the raw-trained scorer. Joint concatenates raw TF-IDF with 23 flags. In order, these are parsing, exact key, compliance, unit error, sign reversal, distractor and [17 static AST flags](../mira/pilot3/verify.py). Signature and six-word tasks have no semantic correctness key. The corresponding zero flag is a placeholder. JSON checks a single result key with a list of integers. Python list checking supports signed decimal integers. Code is never executed.
* Hard family routing chooses the family first, then its highest conditional candidate. Soft hierarchy adds family log scores and conditional log probabilities. These supervised family classifiers differ from the family accuracy reported by summing probabilities of an ordinary eight-way model. A binary specialist redistributes mass when the two leading candidates are Qwen500 and Coder1500. Sheer specialization cannot fix misrouting to a third candidate.
* [Set network](../mira/pilot5/net.py) uses 1,024 hashed 1–4 character features plus flags, a 64-wide projection, one four-head Transformer layer, learned attention pooling and an eight-way head. Twenty-two epochs, AdamW .0015, 64 sets per batch, random response masking, dropout .15 in projection and .1 in attention. For contrastive learning add .15 times a supervised contrastive loss, temperature .15, about double weight on cross-size hard negatives in the denominator. Average logits over seeds 17, 43 and 91. The hybrid averages raw, joint and attention. No pretrained encoder was newly trained. Pilot 4 remains the historical MiniLM comparison on different data.
* Slot order is fixed by a shared shuffle. Sum linear scores to eight and use attention within each set. Beyond eight, average panel-level scores over disjoint groups, using the eight-slot temperature. For hierarchy and specialist, route on the accumulated logits and then scale. Longer aggregation makes no independent-likelihood claim. The 24-slot curve groups consecutive triplets, while 64-slot stopping follows three separate eight-panel trajectories and inspects each at 24. Never count prefixes as independent.
* Choose temperature per method and short horizon by NLL on four calibration panels crossed with two known instructions. The 64 source-condition decisions reuse four compositions. ECE has five equal-width bins. Stop only after identical leaders on consecutive scheduled budgets and probability ≥.90 from slot four onward. Report accuracy only alongside coverage. AUROC uses higher confidence for known sources. Leaving out Liquid refits vocabulary, classifier and calibration on six targets. Coder7B stays out of all training and selection. No new-source threshold tuning.
* Search uses a paired whole-panel bootstrap retaining all sources and both modes in a selected panel. Five candidate weights share the same pair of bank fits at each seed. It is a fixed grid over fusion weights. The separate architecture comparisons are locked ablations. Failed candidates remain in the ledger. The post hoc [margin decomposition](../reports/pilot5-margins.json) rechecks stored logits before decomposing the augmented linear scores. It is descriptive and does not change a policy.
