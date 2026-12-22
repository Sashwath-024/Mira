# Reference answers failed to transfer to another publisher

The [initial comparison](verification942.md) improved within a benchmark. We tested the same 86 usable Pi references from 13 configurations on [cfahlgren1's 3D benchmark](https://huggingface.co/datasets/cfahlgren1/oneshot-3d-bench-traces/tree/bca8ef924ed3718adb881367457459478c5d7df0) under CC BY 4.0. The analysis masks paths and identifiers and uses final answers only. Two previously examined tasks, 23 valid of 30 attempts. Five ambiguous and two label conflicts remained excluded per [prior audit](matched938b.json). No normalized query prefix matched the reference bank. The [protocol](../research/reference943.md) froze selection, operating thresholds and comparisons before this replay. This is development evidence.

|13 candidates|Correct before rejection|Kept supported|Right among kept|Accepted other target|Accepted outside 20|
|---|---:|---:|---:|---:|---:|
|Original restricted|2/11|8/11|2/8|0/3|7/9|
|Simple cosine|2/11|0/11|undefined|1/3|3/9|
|Learned similarity|2/11|7/11|2/7|2/3|5/9|

All three got one correct per task. The 11 include eight Claude answers and three GPT answers. The three other targets were GPT-6.2 Astra, GPT-6.2 Sol and GPT-6.3 Astra. The original unrestricted model identified 2/14 before rejection. All nine outsiders used Pi while supported replies used native clients. Client and membership are confounded. The previous experimental zero and these restricted scores have different candidate sets. No reliable improvement over the original.

The top-two gap cutoffs came from the 40th percentile on valid known Pi examples, withholding each prompt. Calibration used five or six references per candidate and deployment used six or seven. The fall to zero known coverage makes the cosine gate unusable here. Do not promote either gate or rerank production results. [Index metadata](reference943.json) · [All task counts](transfer943.json).

## Local research use

With 942 available, run `.venv\Scripts\python.exe -m mira.unified.reference943 build` then repeat with `evaluate` for network replay. Use `query` for offline inspection only. The private index contains numeric features, existing training vocabulary, prefix hashes and coefficients. No raw chat stored. AI-assisted code, analysis and independent review. About 1.2 MB of additional private artifacts. $0. All earlier results and the default model remain intact.

For a consumer-app check use [paired prompts](../MIRA%20paired%20prompts.html). Keep user-reported configurations separate, count each answer once, never treat app names as verified versions. More useful training requires multiple independent sources per version with overlapping topics, plus unrelated models from those same sources. Compare on unseen publishers and prompts with frozen rejection thresholds. No new architecture choice until gains survive that test.
