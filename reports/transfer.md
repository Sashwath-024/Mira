# Can MIRA identify a version from one answer?

**Decision • keep both challengers experimental.** The form score rose from 2.5% to 8.5%, but correct predictions came from just three releases. A new publisher exposed a large regression. The broader rejection models let more outsiders through. No change to the Unified Lab default.

## Real coding conversations

Thomas Mustier's public [Pi session collections](https://huggingface.co/thomasmustier/datasets), including [Pine of Glass](https://huggingface.co/datasets/thomasmustier/pine-of-glass-sessions), record project work with per-message provider and model fields. We checked the publisher's MIT and review disclosures and verified files against pinned blob IDs. These are client logs. They cannot independently establish the provider's internal serving revision. No routing guesses. One developer, five contributing projects and related replies within sessions limit generalization.

Across 302 sampled files from ten projects, 23 replies from 12 files met the criteria. The two separate samples are [18 replies](transfer-sessions.json) and [5 replies](transfer-later.json). Only completed text-only assistant messages were eligible. Tool calls, mixed reasoning, unmatched IDs, potential sensitive text and duplicate prefixes were excluded. Only aggregate counts and provenance were kept. The strict text gate selects a narrow subset. No user turns or traces were used as features.

| Logged version | Replies | Frozen correct | Expanded correct |
|---|---:|---:|---:|
| Claude Fable 5 |3|0|0|
| Claude Fable 5.1 |3|0|0|
| Claude Opus 5.5 |5|5|3|
| GPT-6 Astra |4|0|3|
| GPT-6 Sol |1|0|0|
| GPT-6.1 Sol |7|0|0|
| Total |23|5|6|

Equal weighting by session changes 21.7% versus 26.1% into **25.0% versus 14.6%**. The separate frozen family screen retained 13/23, correctly naming the family on 8/13. These are known-only data. An always-6.1-Sol guess would score 7/23 after observing prevalence. This is a sanity check only.

Missing from this real-work sample are Claude Fable 5.2, Haiku 5.5, Opus 5, Sonnet 5 and 5.5, Gemini 4 Argon, Carbon, Hydrogen and Neon, GPT-6 Luna, 6.1 Terra, 6.2 Astra and Sol, and 6.3 Astra. Future work needs multiple independent contributors using overlapping versions on similar tasks. Collect final answers with explicit sharing permission, exact client ID, provider, date, task and session grouping. Reserve entire contributors and newer dates for evaluation. A large pasted answer still counts as one trial.

## Controlled tasks

The [frozen plan](../research/transfer-plan.md) adds 500 professional-task answers from [AI Professions](https://huggingface.co/datasets/aiprofessions/prompt-benchmark), CC BY 4.0, with matched run-one headers across 100 tasks, including Argon medium grouped with Argon. The [new publisher](https://github.com/machinesawake/ep01-yes-man), Machines Awake, CC BY 4.0, supplies 108 answers with matching requested and served IDs for Sonnet 5.5, Opus 5.5 and Hydrogen. The latest alias and other models were excluded. Both sources are staged. We masked identifiers, removed metadata and kept outputs private. See [input receipt](transfer-input.json) and [prior source credits and rights](unified.md).

The shared 20-class conditional word and character model now fits 2,631 answers across four panels. Six RISE training answers were removed under the expanded prefix check. The contrast measures that change together with the additional panel. All methods use only one answer and always compete over 20 labels. Rank uses averaged within-panel similarity ranks. Nearest uses the largest single-view reference cosine. Results count correct guesses over all attempts, including missing attempts as failures.

| Development source | Attempts | Frozen | Expanded | Rank | Nearest |
|---|---:|---:|---:|---:|---:|
| Tax forms |200|5|17|13|9|
| Science |920|102|172|130|101|
| Magazine pages |190|10|14|9|8|
| Meeting minutes |171|8|9|8|9|
| Finance |96|85|77|44|72|
| Machines Awake |108|35|16|36|29|

[By-label predictions](transfer-results.json) show that the original form classifier always predicted Opus 5 or 5.5. The expanded classifier guessed Astra 109 times and Opus 5.5 another 79 times. Only Astra (10), Opus 5.5 (6) and Sonnet 5 (1) yielded hits. Uniform chance is 5% on these balanced forms. The paired difference was +6 percentage points, with a descriptive 95% item bootstrap interval of +4 to +8.5 over only ten already exposed forms. This interval cannot measure uncertainty about new sources or models. No final evaluation was opened.

## Rejection

[RISE Humanities Data Benchmark](https://github.com/RISE-UNIBAS/humanities_data_benchmark), University of Basel. Project-authored material CC BY 4.0, third-party rights reserved. Private analysis of reported output text. Shared item IDs and JSON normalization help comparability. Prompt filenames, benchmark versions and collection dates differ, especially on magazine pages. Matched inputs do not guarantee identical rendering or instructions. Two document tasks provide no validation for everyday chat.

* [First test](transfer-rejection.json) used Grok and Kimi as training negatives. A 70% target on book adverts retained only 125/361 known replies on the two held tasks. At that retention the specialist accepted 53/113 valid outsiders across six reserved IDs versus 34/113 for the screen. One of 114 attempts lacked usable text. Correct family calls among retained known answers were 59/125 versus 57/125. The unchanged screen cutoff retained only 15/361 known replies.
* [Second test](transfer-background.json) added those six negative IDs on training tasks only. The four new reserved IDs were Inkling Small, Command A Plus, Ministral 3B and Muse Wonder. Muse Spark was a training negative, so Wonder tests a new ID within a seen family. The Inkling configuration adds the DeepInfra host suffix to the recorded model field. Intake initially stopped on this mismatch. An explicit mapping checks that exact pair. Eight of 76 outside attempts lacked usable text. With a nominal 60% retention comparison and all cutoff ties included, screen and specialist retained 217/361 known answers, identifying the family correctly on 100 and 97 respectively. They falsely accepted 35 and 51 of 68 valid outsiders. The combined ranking retained 225/361, correctly identified 100 and falsely accepted 48/68. Ties prevent an exactly matched comparison for the combination. These retrospective thresholds cannot be used in production.

## Reproduction and checks

Local CPU, $0. AI-assisted implementation and independent read-only reviews. Plans [932B](../research/transfer-sessions.md) and [933](../research/transfer-followup.md) precede their respective evaluations. With existing private unified inputs and frozen models, run the following using the project interpreter. Network stages use public pinned files. Session evaluations re-read the source in memory. No weights or conversation content in Git.

~~~text
python -m mira.unified.expand
python -m mira.unified.transfer
python -m mira.unified.outside
python -m mira.unified.sessions
python -m mira.unified.sessions --later
python -m mira.unified.background --download
python -m mira.unified.background
~~~

125 tests passed. Dependency and plan checks and legacy reproduction passed. The original smoke audit still fails its completion gate with two usable blocks out of twelve. No general accuracy estimate or release recommendation follows from these experiments.
