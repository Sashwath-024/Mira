# One-reply identification after adding GPT and Gemini examples

[Launch Neural Lab](../Start%20MIRA%20Neural%20Lab.cmd) and select **Expanded (949)**. The original remains selected by default. A named match is experimental. The forced guess ignores rejection. This study evaluates one reply without the question. No per-reply network access or saved user history.

**Decision.** The new examples helped on a held task from the same study. Improvement was much smaller elsewhere. High retention increases false matches, particularly on unfamiliar sources. Keep both versions for comparison. No performance claim for consumer chat, exact backend routing or reasoning effort.

## Model and data

We used the Apache 2.0 [Mighty Models, Terrible Teammates v2 release by gkaissis](https://huggingface.co/datasets/gkaissis/mighty-models-terrible-teammates/tree/7b9138ad9803b1bdf993297f46fa6a60042479ac). These are controlled inter-agent interactions. Each of 10,528 turns had a unique accepted call ID, a published ledger join, consistent version and provider fields, and matching episode, seed and speaker. The main table lacks independent raw stop receipts. For a separate handoff exercise, 2,546 of 2,560 replies matched a unique successful stopped attempt. Fourteen failed. No hidden reasoning, ratings, action objects or partner fields entered inference. We masked handles and model names, removed sensitive-looking outputs and saved only numeric fingerprints and hashed episode identifiers. File integrity and recorded identities cannot certify the serving infrastructure.

[Precommitted design](../research/team949.md) · [Controls](../research/team949-controls.md) · [Input audit](team949.json) · [Counts, thresholds and comparisons](transfer949.json)

Calendar, goalpost and the linked handoff cases supplied training. Triage supplied additional calibration. Code handoff was held out. Across all training tasks, 394 replies failed input screening and 620 same-version prefixes repeated. Of 7,848 retained training records, 5,625 were from enrolled versions, including **2,203 GPT and 1,572 Gemini**. The rest include 958 Kimi negatives for the screen and other outsiders kept out of fitting. No fitted model saw a test or calibration prefix from this study. Wording, common templates and paraphrases can recur. Cleaned prefixes use 192 normalized characters only for deduplication, never as an inference length cap.

The three-seed neural network used the earlier 944 architecture with the same version-balanced panel weighting. It trained on 8,782 replies across 20 versions. The new screen balanced both sources and membership classes. It used the old feature scaling and an independent cutoff targeting at least 85% known retention on each calibration source. No thresholds were chosen using test accuracy. No sealed samples or paid services were used.

## Before rejection

| Source | Previous | Expanded | Family correct, expanded |
|---|---:|---:|---:|
| New coding handoff, four known versions | 211/1,386 | 568/1,386 | 708/1,386 |
| Earlier research owners | 316/478 | 314/478 | 455/478 |
| One developer | 70/106 | 73/106 | 97/106 |
| Seven shared questions | 21/189 | 32/189 | 173/189 |
| Forms covering all 20 | 11/200 | 14/200 | 98/200 |

The 20-version form result comes entirely from GPT-6 Astra and Claude Sonnet 5. It remains below the previous linear comparator at 16/200. Single-developer GPT performance was 4/26 versus 3/26. On the shared questions, GPT-6 Astra rose from zero to 12 correct while other GPT versions stayed at zero. Previous sources are exposed development sets. No single pooled number estimates real-world accuracy.

| Held coding task | Attempts | Eligible | Previous correct | Expanded correct |
|---|---:|---:|---:|---:|
| Claude Opus 5.5 |432|190|168|187|
| GPT-6 Astra |240|180|43|166|
| GPT-6.2 Astra |384|297|0|94|
| Gemini 4 Neon |330|209|0|121|

All-attempt accuracy rose from 15.2% to 41.0%. The paired 95% descriptive bootstrap interval for the gain was +22.5 to +29.2 points by episode and +16.7 to +34.2 points by seed. Only 175 episodes and eight seeds underlie these results. Macro across the four versions rose from 14.2% to 43.4%. Speaker A had 353 eligible of 690 known replies, with 216 correct versus 65. Speaker B had 523 eligible of 696, with 352 correct versus 146. The report includes partner counts.

**Eligibility matters.** The cleaner excluded 510 known and 284 outsider attempts. Rules for email markers, code-like strings and paths can select against some roles and versions. Missing and filtered messages were counted together. Among eligible known replies only, the expanded network got 568/876 (64.8%). That figure omits difficult inputs and is secondary.

## Rejection with the same expanded version predictor

Each cell shows known kept, known correctly named and outsiders accepted, in that order. The threshold-only column changes the old cutoff using the same calibration sources as the expanded screen.

| Source and eligible known / outside | Original gate | Threshold only | Expanded gate |
|---|---:|---:|---:|
| Coding handoff 876 / 430 |343, 212, 123|696, 463, 308|658, 467, 195|
| External work 478 / 166 |240, 176, 24|376, 257, 93|399, 276, 60|
| Shared questions 184 / 125 |65, 7, 6|161, 28, 32|167, 31, 58|

At the expanded setting, 276 of the 459 total external work names were correct, including outsiders in the denominator. On the coding test, 92/259 Kimi negatives passed. Unfamiliar Meta and Qwen passed 42/110 and 61/61. Rejection of a completely unfamiliar family remains unresolved.

**Same retention comparison.** Retrospectively keeping 744 known coding replies, false accepts fell from 345 to 260. Keeping 406 external work replies, they fell from 111 to 64, while 283 versus 280 retained answers were correctly named. Keeping 156 shared-question replies, false accepts rose from 31 to 44. These operating points use scored labels for description and are not the UI thresholds.

## Reproduction

From a prepared [944 environment](../docs/neural944.md) run the two commands below. The first uses four pinned files, about 12 MB total. The second is offline. Original weights remain intact. Independent agent review covered methodology, split checks and masking limitations. AI-assisted implementation and analysis.

```powershell
.\.venv\Scripts\python.exe -m mira.unified.team949
.\.venv\Scripts\python.exe -m mira.unified.transfer949
```

The next decision requires comparable real user questions across more versions and independent publishers, particularly Gemini. Weight per-version performance and show rejected known replies alongside outsider acceptance. Do not promote on the controlled gain.
