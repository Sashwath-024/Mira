# Single-reply version identification on coding sessions

**Keep the current lab experimental.** Separating two groups of replies does not tell us which of twenty models wrote a reply. On 25 sessions with no previously scored eligible reply, both classifiers and the average of their probabilities identified **1 of 54** correctly. Giving each session equal weight yields 4%. Some source files had been inspected earlier. These are development observations.

## Source and scope

[Thomas Mustier's Pi sessions](https://huggingface.co/datasets/thomasmustier/pine-of-glass-sessions) and nine related project collections, MIT as declared by the publisher. The [intake code](../mira/unified/sessions.py) pins each revision. See the [frozen plan](../research/visible-plan.md), [earlier sample](transfer.md) and [aggregate results](visible.json). One developer, correlated projects and a changing mix of clients and releases limit interpretation. The client records provider and version. Independent serving attestations are unavailable.

The check revisited 302 files and added 66 more. Of 819 candidates, 761 remained from 219 sessions after excluding prefix overlap with training, prior samples and earlier candidates. This estimates performance on distinct prefixes and may suppress common identical answers. JSON decoding transiently materialized entire records. Only masked visible assistant text entered classification. 416 eligible records contained a separate thinking block. No reasoning content, conversations or individual predictions were saved. This is a replayable evaluation cohort with aggregate results, not a stored training corpus.

| Client ID | Additional target replies |
|---|---:|
| Claude Fable 5 |59|
| Claude Opus 5.5 |10|
| GPT-6 Astra |1|
| GPT-6 Sol |9|
| GPT-6.1 Sol |4|

Combined with the earlier 23 replies, there are 106 distinct target examples across six labels. Fourteen remain missing, including all four Gemini versions. The other 678 replies in this study come from numbered GPT-5 and Claude Opus 4 settings. No test of previously unseen providers is implied.

## Comparison

| Method | Exact hits on 83 | Exact hits on 49 retained | Older accepts out of 678 | AUROC |
|---|---:|---:|---:|---:|
| Original |10|9|66|0.857|
| Expanded |9|9|359|0.517|
| Mean probabilities |10|10|255|0.657|

All 20 classes competed. The largest softmax value served as a ranking score. Each retrospective cutoff used the same known replies to retain 49/83, or 59%. This is separate from the lab's family screen. The original ranking's AUROC fell to 0.640 within GPT and was 0.878 within Claude. Different proportions of families, time periods and answer types can drive pooled results. Guessing Fable 5 throughout would have yielded 59/83 with hindsight.

Among the 54 replies outside previously contributing sessions, the original ranking retained 32 and accepted 41/678 older replies at a separately calculated cutoff. Only 1/32 retained target replies was correctly identified. Nine of the ten total hits came from the 29 replies in sessions represented previously. Neither group supports deploying a confidence threshold.

## Decision and reproduction

Prioritize a matched dataset across developers, projects, versions and dates. Collect client-recorded provider and model fields alongside consent for the intended use. Hold out entire contributors and measure both exact accuracy and rejection of related versions. Require a gain over a prevalence baseline on held-out contributors before promoting any classifier. No additional benchmark-only fitting in this check.

Run the project interpreter with `-m mira.unified.visible` using existing local unified artifacts and public network access. CPU only, no fitting, no final-set access, $0. AI-assisted code and independent read-only review. 129 tests passed. The older smoke completion gate remains at 2/12. The research search for further publishers stopped when automatic approval review reached its usage limit.

The cleanup retired 15 SHA-256 verified public generator downloads and 42 byte-matched temporary fragments, freeing 39,447,896,064 bytes. The [restore guide](../docs/storage.md) covers generation and original weight audits. The classifier artifacts, saved responses, runtime and reports remain in place.
