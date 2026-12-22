# Why a perfect weekly score does not solve MIRA

**Decision** — keep the original app. The new mixture got 3/14 eligible answers right on unrelated coding tasks versus 2/14 for the app and 0/14 for the last experiment. Both the app and mixture accepted 3/9 valid outsiders. This change amounts to one extra correct identification on two already examined tasks. No reliable rejection gain.

## What the new data measures

The public CC BY 4.0 Lockoutgate transcripts cover [week 1](https://huggingface.co/datasets/lockoutgate/3model-mainnet-week1), [week 2](https://huggingface.co/datasets/lockoutgate/3model-mainnet-week2) and [week 3](https://huggingface.co/datasets/lockoutgate/3model-mainnet-week3). The study used the last line only when a record had exactly one speech line and it was terminal. Tool fields and identifiers were excluded from classification. Numeric values, paths and model names were masked. JSON parsing transiently materializes the record. No raw records stored.

These are configured agents running in one shared environment. Session history, roles, account state, wrappers and recurring output formats can all identify an agent. The transcripts cannot prove the serving revision or identical prompts. This gives comparable operational evidence for Gemini 4 Hydrogen alongside GPT-6.2 Sol and Claude Sonnet 5.5. It adds no verified user-chat version. The previous nine gaps remain.

| Week 3 setting | Recorded attempts | Eligible | Ineligible |
|---|---:|---:|---:|
| GPT-6.2 Sol |400|400|0|
| Gemini 4 Hydrogen |392|275|117|
| Claude Sonnet 5.5 |400|384|16|
| Total |1192|1059|133|

[Precommitted design](../research/work940.md) and [results](weekly940.json). The first week supplied 982 labeled replies. The second provided 1,006 for calibrating a domain detector. Both the three-way specialist and the mixture with the original 20-way classifier scored 1,059/1,059 eligible replies, 88.8% of recorded attempts. The detector put at least half its weight on the specialist for 1,057 replies. Restricting the specialist to the three labels' existing probability mass scored 606/1,059. The unmodified classifier and previous pair refit scored zero. The three-way classifier cannot establish performance on the other 17 versions.

The first matching rule had zero complete triples. Session counters can differ by account. The [follow-up](../research/work941.md) aligned week 3 using the tick number and nearest UTC quarter-hour, accepting a five-minute spread and only one record per model. There were 264 complete triples. The three-way specialist got 792/792 there. Full input is called original inside the weekly subsection of the [replay receipt](check940.json). On all 1,059 inputs a median-length baseline got 768 right. Using just the first 200 characters got 1,057 and lowercased letters and spaces got 1,056 with the same frozen specialist. These checks do not exclude templates. There were 38 repeated prefixes within week 3. Six session counters in one sequence cannot support a generalization claim, even though resampling all-correct blocks gives a degenerate interval.

## Transfer and rejection

[One-Shot 3D Bench traces](https://huggingface.co/datasets/cfahlgren1/oneshot-3d-bench-traces), CC BY 4.0, same 23 valid replies as [the prior study](work937.md). Exact forced choices and the entropy rule are separate. At the original cutoff the mixture accepted eight known replies, identifying three correctly, compared with two correct among seven accepted originally. The weekly detector assigned less than half weight to its specialist on every reply. A small mixture weight can still change the prediction. The direct three-way control has an incompatible entropy scale and cannot be used to judge rejection. Neither the weekly nor coding results establish general accuracy.

## Source and storage audit

[Archive reader](../mira/unified/bounded.py) and [source revisions](../mira/unified/halo.py). Independent review and malformed-input tests preceded public use. The initial pass rejected 14 DevMortimer archives and one naazimsnh02 archive on unsupported entry types and stopped at an HTTP 401 metadata error. The [resumed pass](halo940-resume.json) skipped the inaccessible WhitehatD pin, rejected one entry-type archive and two path-restricted archives, and found no supported message-level labels in the remaining 4,195 records. No archive was extracted, no rejected source used in training. Earlier import errors were corrected before scoring.

Use the project interpreter with mira.unified.weekly and mira.unified.check940 via the -m option. The bounded archive audit is separate. Model weights and feature vocabulary stay in private runs. AI-assisted code and independent reviews. No paid inference, no final test access, $0. Disk use stayed near 8.73 GiB. 147 tests passed and legacy reproduction matched. Original smoke completion remains 2/12.

## Next decision

Require comparable, permissioned replies from multiple target releases and independent publishers on overlapping tasks before another general model claim. Hold out both users and clients. Score each label equally, include the strongest constant baseline and publish correct known identifications together with retention and outsider acceptance. Preserve the 3D set as a regression check only.
