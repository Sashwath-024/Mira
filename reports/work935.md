# Single-reply identification on public research sessions

**Decision** — retain the original app. A focused model found three additional correct releases in an exposed 54-reply comparison, but it missed 46 of the 49 Fable 5 replies. No GPT reply was identified correctly there. Neither the 20-way model nor the rejection threshold is ready for deployment.

## Independent reproduction projects

[Plan](../research/work935.md) · [Pinned publisher and file credits](work935-index.json) · [Aggregate breakdown](work935.json)

Of 269 open-license dataset cards checked, 161 matched the disclosure and file criteria. The sample covered 214 plain JSONL files across 149 repositories. Ten files failed schema parsing. Eligible replies came from 54 files across 47 repositories. Every selected file was checked against its Git or large-file digest. File hashes protect against data drift. Labels come from per-message model fields or provider metadata. They do not independently attest the serving backend. Provider is inferred from the explicit version namespace when absent. Neon High is grouped with Neon. No effort inference.

| Reported label | Eligible | Groups | Original correct |
|---|---:|---:|---:|
| Claude Opus 5.5 |758|21|471|
| Gemini 4 Neon |75|2|1|
| Claude Sonnet 5.5 |67|2|0|
| Claude Fable 5.2 |15|1|2|
| Claude Haiku 5.5 |11|1|0|
| GPT-6.1 Sol |1|1|0|

The original classifier scored 474/927, the expanded classifier 264/927 and the probability mean 346/927. A constant Opus guess scores 758/927. The original repository mean was 59.2%. Across 23 linked publisher and paper groups the mean was 59.0%, with a descriptive group bootstrap interval of 47.6% to 69.8%. Author accounts and paper numbers link some forks. Different accounts may still overlap. Only one release reached the four-group feasibility criterion. The planned multi-label specialist was skipped. No eligible older versions in this sample.

Of 927 replies, 684 carry explicit message stops, 48 have a Lor turn stop with no matching tool call for the response and 195 lack a stop field. A turn stop cannot prove the individual message completed. All 684 explicit message stops are Claude. The only GPT example lacks stop information. The 732 message or turn stops yielded 406 original hits. Client, topic and model are entangled. The 50 duplicate exclusions include normalized prefix overlap against fit data or within collection. Historical Pi response prefixes were unavailable during this first pass. Unsupported records, tool events and failures are counted separately in the report.

Together with the [earlier developer study](visible.md), there is client-recorded coverage for ten of twenty releases. Missing are GPT-6 Luna, 6.1 Terra, 6.2 Astra, 6.2 Sol, 6.3 Astra, Claude Opus 5, Sonnet 5 and Gemini 4 Argon, Carbon and Hydrogen. Staged benchmarks and session-only aliases do not fill these gaps.

## Training against the original failure

[Follow-up plan](../research/work936.md) · [Detailed results](pair936.json)

The earlier 1/54 result motivated this design. It is development evidence. The pipeline rechecked the original file grids, counts and original scores before fitting. No Pi replies entered fitting. A class-balanced linear classifier trained on 134 Fable 5 replies from 26 files of [armand0e and Glint Research's MIT collection](https://huggingface.co/datasets/armand0e/claude-fable-5-claude-code) and 627 Opus 5.5 replies from 45 files in the research cohort. The duplicate Glint collection was excluded. The filter removed 16 overlapping prefixes. Class and source remain confounded.

The primary variant shares the original two releases' probability mass equally between the original conditional distribution and the new classifier. All 18 other probabilities are unchanged. The likelihood variant instead applies an opposite logit adjustment to each of the two releases. All 20 possibilities competed.

| Method | 54 external-session replies | Equal session weight | All 83 |
|---|---:|---:|---:|
| Frozen original |1|4%|10|
| Within-pair adjustment |4|14%|17|
| Likelihood adjustment |4|14%|16|
| Assign all pair mass to Fable |49|80%|59|
| Always Fable |49|80%|59|

The 54 replies came from 25 sessions without previously contributing answers. Of those, 49 were Fable 5, one Opus 5.5 and four GPT. The pair had enough combined probability to win on all 54. Neither trained variant overcame the skew. The original 83-reply cohort includes these 54. Its remaining replies are correlated with earlier sessions.

## Rejection of older versions

The comparison matched 32/54 target replies retained. Each method got one accepted version right, giving 3.1% accepted accuracy. Counts of false accepts among 678 older GPT and Claude replies follow.

| Classifier | Maximum probability | Negative entropy |
|---|---:|---:|
| Original |41|21|
| Within-pair |56|19|
| Likelihood |98|48|

Negative entropy gives higher scores when probability is more concentrated. Switching the score alone explains 20 of the 22 fewer false accepts. With maximum probability the new classifier actually did worse. On all 83, the within-pair entropy ranking retained 49 with 11 correct and accepted 25/678 older replies. Thresholds were calculated on these same examples for comparison. No unseen-provider validation, calibrated operating point or independent improvement claim.

## Reproduction and storage

Use the existing private MIRA environment and prerequisite artifacts. Run the following from the project root with the project interpreter.

~~~text
python -m mira.unified.work_eval
python -m mira.unified.pair
~~~

The pinned index lists repository, revision, declared license, byte length and blob digest. Public metadata can recover file locations when the local survey cache is absent. Avoid replacing the pinned survey with a live search. JSON records were decoded in memory. Only filtered visible answers entered the models. Raw messages, tool logs, reasoning and individual predictions were not saved. The private feature vocabulary and fitted weights stay under runs. Publisher licenses and source attribution are listed per repository. No redistribution of source text or weights. Exposure to opt-in coding work alone does not establish everyday conversation performance.

Local CPU, no paid calls, no final evaluation access. AI-assisted code and independent read-only reviews. 136 tests passed, legacy reproduction matched, original smoke completion still fails at 2/12. Project size after work was about 8.725 GiB. Next priority is shared assignments across independently logged versions and contributors with free, permissioned exports, especially missing GPT and Gemini releases. Any future cutoff must be set on separate development data and tested on new contributors.
