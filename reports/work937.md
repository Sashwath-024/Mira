# Does the Claude adjustment transfer to other versions?

**Keep the app unchanged.** The focused classifier distinguished two Claude releases across a new publisher split. It failed on every eligible target in a separate matched coding exercise. The earlier 54-reply score is strongly driven by label prevalence.

## Evidence for the ten missing releases

| Version | New real-work evidence | Controlled paired tasks, usable out of two |
|---|---|---:|
| GPT-6 Luna | None | 1 |
| GPT-6.1 Terra | None | 2 |
| GPT-6.2 Astra | None | 1 |
| GPT-6.2 Sol | 9 linked client records from one repository | 1 |
| GPT-6.3 Astra | None | 1 |
| Gemini 4 Carbon | 23 publisher-reported sessions only | — |
| Gemini 4 Hydrogen | One reported session failed the eligibility criteria | — |
| Gemini 4 Argon | No eligible real-work data | — |
| Claude Opus 5 | No eligible real-work data | — |
| Claude Sonnet 5 | No eligible real-work data | — |

The [previous ten](work935.md) had model fields on individual messages or in provider metadata. The newly linked GPT release raises coverage to 11/20 if consistent client-turn context counts. The strict earlier tier remains 10/20. Neither amounts to independent provider attestation. The two controlled tasks do not count as natural conversations. Developer work and research tasks may not transfer to ordinary chat.

[Codex replay](client938.json) used the [Apache 2.0 research sessions](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/tjunjie1408-neurips26-repro-agent-traces). The scan of 332 candidate files required a consistent provider and version, matching turn IDs across usage and completion, and a unique final text matching the completion event. Both models missed all nine. The refit retained one with its entropy cutoff, also incorrect.

A [separate Lor audit](linked937.json) of 206 files required consecutive response, metrics and stop events with consistent provider IDs, model and parent links. The earlier response-ID filter can lose legitimate messages when publishers collapse identifiers. The replacement found 50 Opus 5.5, three Neon and one Sonnet 5.5 replies with full links. These can overlap earlier data. One GPT-6.2 Sol and one Opus reply had collapsed links and were kept out of verified totals. Seven files were incompatible.

The [reported-only study](reported939.json) used [jomasego's CC BY 4.0 project](https://huggingface.co/datasets/jomasego/neurips-2026-exploring-starts-trace). The publisher removed provider and stop events. The table, session ID and record counts agreed for 133 files. Of these, 76 had a unique terminal visible reply meeting the screen. No two labels shared the same full normalized user prompt. Both classifiers scored 13/74 on enrolled versions, all Opus 5.5, with zero hits on the 23 Carbon, two Neon and 19 GPT-6.2 Sol replies. Two older or outside examples cannot validate rejection. Use only as a descriptive check.

## What changed in training

[Plan](../research/work937.md) · [Fit and counts](refit937.json) · [Previous comparison](pair936.json)

The classifiers still compete over 20 labels. For Fable 5 and Opus 5.5 only, the new model redistributes their combined probability using class- and file-balanced word and character logistic classifiers. The fit used 134 Fable and 354 Opus replies after exclusions. The new Fable publisher is [AlinCiocan, CC BY 4.0](https://huggingface.co/datasets/AlinCiocan/fable-5-claude-code-traces). Training Fable came from [armand0e, MIT](https://huggingface.co/datasets/armand0e/claude-fable-5-claude-code). Opus came from the [935 sources](work935-index.json), split by publishing organization with overlapping paper IDs excluded. The organization holdout was used in a previous fit. Source still predicts class.

| Method | Publisher holdout, 308 | Equal-label recall | Exposed Pi, 54 |
|---|---:|---:|---:|
| Original 931 | 155 | 33.0% | 1 |
| Refit with half adjustment | 207 | 59.2% | 9 |
| Refit with full adjustment | 246 | 79.3% | 46 |
| Always Fable | 73 | 50% | 49 |
| Always Opus | 235 | 50% | 1 |

The earlier 936 half adjustment scored 4/54. The new full adjustment got 57/73 Fable and 189/235 Opus correct across 31 holdout files. File-balanced accuracy was 79.3%. On Pi all 46 hits were Fable. Equal-label recall was 18.8%, file-balanced accuracy 74.4%. The model got none of the other five replies right. This sample has been repeatedly examined. It is unsuitable for estimating production accuracy.

## Rejection

Negative entropy thresholds were fixed using 29 separate previously scored positive replies. On Pi the original retained 46/54 with one correct and accepted 62/678 older versions. The full refit retained 43/54 with 40 correct and accepted 72/678 older versions. The half adjustment retained 45/54 with eight correct and accepted 47/678 older versions. At retrospective matched retention of 32/54, false accepts were 21 original, 17 half and 18 full. Those matched cuts use the evaluation distribution. No reliable rejection gain follows.

## Cross-task failure

[First run](matched938.json) · [Corrected run](matched938b.json) · [Matched task source, CC BY 4.0](https://huggingface.co/datasets/cfahlgren1/oneshot-3d-bench-traces)

Two 3D assignments across 15 models gave 30 attempts. A parser correction excludes Claude request-log copies and accepts repeated identical Codex context when one final text uniquely matches completion. Four GPT sessions remained ambiguous. All eight Claude messages and six GPT responses were eligible. Of 12 outside attempts, two DeepSeek version suffixes did not match and one completion was ambiguous. Client and provider are confounded.

| Task | Known usable | Original hits | Full hits | Valid outside | Entropy false accepts, original / full |
|---|---:|---:|---:|---:|---:|
| Aircraft | 8/9 | 1 | 0 | 5/6 | 2 / 3 |
| Locomotive | 6/9 | 1 | 0 | 4/6 | 1 / 2 |

The entropy screen retained seven known replies originally with two correct, and eight with none correct after refitting. Both rejected every eligible GPT reply. Maximum-probability false accepts increased from three to six. These are two tasks, with the same clients for each family.

[Earlier-panel replay](regression938.json) moved from 245 to 250 hits over 1,685 exposed attempts. The 18 other labels gained 13 hits through changed competition. The adjusted pair lost eight net. Finance regressed from 85 to 79. No promotion.

## Reproduction and decision

Use the existing private environment, source survey and weights. Run the project interpreter with each module below. Pinned public replay requires network. Session records are decoded in memory. Only masked answers enter classifiers. No raw logs, private weights or trace contents in Git. Local CPU, $0, AI-assisted implementation and independent read-only reviews. 142 tests passed, legacy reproduction matched, legacy smoke completion still failed at 2/12. Disk use was about 8.726 GiB.

~~~text
python -m mira.unified.refit
python -m mira.unified.linked
python -m mira.unified.matched
python -m mira.unified.matched --revised
python -m mira.unified.client_score
python -m mira.unified.regression
python -m mira.unified.reported
~~~

Keep the next training comparison independent of these exposed outcomes. The priorities are consented exports with version fields on each turn, overlapping tasks across independent users and clients, and reserved publishers with older versions. Do not use the two-label correction globally.
