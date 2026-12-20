# MIRA 12 • Can we identify a model in two replies?

19–20 December 2026 IST · Local live study and separate published-data tests · **Keep the previous defaults**

**Two selected questions identified 215 of 288 known cases (74.7%).** Shuffling gave 206 (71.5%). The proposed rejection rule still accepted 49 of 72 unfamiliar cases at two questions. Both changes missed their advancement criteria. This was a new bank tested with the existing verifier, without retraining.

[Protocol](../research/pilot12-protocol.md) · [Full local results](pilot12-local.json) · [Personal comparison and reproduction](../docs/pilot12.md)

## What was live?

All 4,896 scheduled calls ran on local hardware. The twelve candidates include the pinned [OpenAI gpt-oss-20b conversion](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF) and Qwen3.5-4B. Google’s [Gemma 4 E2B checkpoint](https://huggingface.co/google/gemma-4-E2B-it-qat-q4_0-gguf) was left out of the candidate list. We used its text-only Q4_0 deployment as a fresh unknown. The other two unknowns, Sailor and Phi, appeared in Pilot 9. All three stayed outside the reference bank and calibration.

**Hosted API calls to GPT, Claude and Gemini were zero.** No eligible free project or inference connector was configured. Free consumer chats do not establish an API entitlement. See [OpenAI API access](https://developers.openai.com/api/docs/quickstart), [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing) and [Gemini pricing](https://aistudio.google.com/docs/pricing). No account was accessed or automatically scraped. The separate personal comparison has no study scores. No data from that tool are used for training or validation.

## Measured outcomes

Each of 32 panels contains four new questions in a shared shuffled order, covering association, writing, structured output and titles. For each question we compared how much a candidate agreed with itself across two independent reference answers versus how much different candidates agreed. The largest differences determined the ranked order before the anonymous replies were scored. Each panel costs 96 reference calls before reuse. The first eight panels set cutoffs. The other 24 contributed one episode per source. The table shows the original rejection score for ranked questions. Raw accuracy counts every known case before rejection.

| Replies | Shuffled correct | Ranked correct | Ranked accuracy | Known coverage | Accuracy among accepted knowns | Unknowns accepted |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 156 | 177 | 61.5% | 248/288 | 168/248 | 53/72 |
| 2 | 206 | 215 | 74.7% | 256/288 | 204/256 | 52/72 |
| 3 | 242 | 237 | 82.3% | 262/288 | 225/262 | 40/72 |
| 4 | 251 | 251 | 87.2% | 264/288 | 243/264 | 32/72 |

At two questions, mean tokens were 179 ranked versus 180 shuffled. The 3.13 percentage point gain had a paired 95% panel bootstrap interval of −2.78 to +9.03 points, exact two-sided sign-flip p=.365 under exchangeability. With an assumed panel SD .20 the design was sensitive to about 11.4 points. It cannot rule out a modest effect. Four questions must coincide by construction. The frozen verifier beat cosine 215 to 199 at two ranked questions. Within the 24 gpt-oss cases, it ranked the true source first 23 times at both two and four questions. This small result is specific to that local configuration.

### Rejection tradeoff

The original check takes the best average verifier score. The challenger adds half its lead over second place. Each was calibrated at the tenth lowest of 96 known cases separately by order and budget. Ties were retained.

| Ranked questions | Rule | Correct known accepts | Known accepted | Sailor accepted | Phi accepted | Gemma accepted |
|---|---|---:|---:|---:|---:|---:|
| 2 | Original | 204/288 | 256/288 | 16/24 | 19/24 | 17/24 |
| 2 | Challenger | 202/288 | 256/288 | 16/24 | 17/24 | 16/24 |
| 4 | Original | 243/288 | 264/288 | 9/24 | 10/24 | 13/24 |
| 4 | Challenger | 247/288 | 271/288 | 9/24 | 12/24 | 16/24 |

The apparent 92.0% precision among accepted **known** four-question cases excludes unknowns. At the test mixture, the original rule returned 296 matches with 243 correct (82.1%). Deployment precision depends on the prevalence of unfamiliar sources. Before rejection, Gemma mapped to Qwen3.5-4B in 11/24 panels. Adding the gap increased false acceptance at four questions and missed the ten-point improvement criterion at two. No new threshold is exported.

## Published GPT, Claude and Gemini groups

This separate exploratory replay reuses [Pilot 11](pilot11.md) labels, splits and reference draws. Some publisher rows have no served model ID. Matching a reported group cannot authenticate a live provider. We did not pool results with the live study.

| Two answers | Shuffled | Ranked | Original unknown accepts, ranked | Challenger unknown accepts, ranked |
|---|---:|---:|---:|---:|
| [Word associations](pilot12-ground.json) | 1804/1944 | 1807/1944 | 135/648 | 191/648 |
| [Questionnaire](pilot12-psych.json) | 233/378 | 227/378 | 99/126 | 105/126 |

A [follow-up](../research/pilot12-shift.md) used 35,360 further publisher records across four previously unused persona instructions. Two-question known totals below sum four conditions, each with 378 episodes and 126 outliers. They share items and are descriptive. [Full counts](pilot12-shift.json) and [source receipt](pilot12-shift-source.json).

| Reference context and method | Known correct | Known accepted | Correct accepts | Unknown accepted |
|---|---:|---:|---:|---:|
| Matching persona, verifier | 639/1512 | 527 | 334 | 159/504 |
| Matching persona, cosine | 773/1512 | 1462 | 764 | 405/504 |
| Default reference, changed persona, verifier | 267/1512 | 1173 | 210 | 385/504 |
| Default reference, changed persona, cosine | 265/1512 | 460 | 86 | 151/504 |

With mismatched instructions the results were close to chance (252/1512). The selected questions also changed with the reference bank. This cannot isolate the effect of instruction alone. The seemingly better rejection with matching-persona verifier came with rejection of most known cases.

Credit cyrusae, [Grounding Gap reproduction](https://huggingface.co/datasets/cyrusae/grounding-gap-exp1), and heihei, [LLM Psychology Raw Experiment Data](https://huggingface.co/datasets/heihei/llm-psychology-raw-data), both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived records retain masked visible replies, item keys, condition, source and sample indices. Excluded telemetry and instructions from scoring. No published responses were used for fitting.

## Integrity and decision

There were 4,860 usable replies out of 4,896. Four strata fell below 95% completion. Smol360 had 28/32, 91/96 and 91/96 on three reference groups. Phi produced 89/96 assessment replies. Incomplete text was excluded, with no replacement. All 655 pre-interruption batch hashes matched the final index. There were 76 sessions including the restart. The 128 distinct prompts use 125 distinct anchor words. One anchor, campsite, occurs on both sides of the split in different tasks. Two others recur within assessment. Only 24 panel groups support the inference. Different process schedules and shared question patterns limit generalization.

Two numerical replays agreed. Independent AI review checked the methods and results. AI assistance covered code and reporting. No service expenditure, sealed access or promotion. Keep the original launchers. Next prioritize a reference-independent check for missing candidates, unfamiliar families and new prompt templates with disjoint anchors. For hosted evaluation require permitted, free-only access with actual model records.
