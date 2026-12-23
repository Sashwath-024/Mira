# MIRA single-reply study • 959–961

**Keep the installed model unchanged.** Training across all 20 versions made a large difference on new prompts from the same publisher. Gains were uneven on independent work. A 3/10 forced Sol result yielded no correct Sol identifications under the prior rejection screen. Gemini Neon remains 0/3 on the small research sample.

## Identifying the exact version before rejection

The primary comparison adds equally weighted evidence from two new classifiers to the frozen conditional network 954. Each middle column adds just one classifier to that same network. Only a single masked answer enters a prediction. No source, question, version or effort metadata enters the classifier. Counts are correct out of known replies. All results are development estimates.

| Group | Known | 954 | + linear | + neural | + both | Family hits 954 → both |
|---|---:|---:|---:|---:|---:|---:|
| SpeechMap held questions | 4000 | 711 | 1918 | 2399 | 2216 | 3092 → 3825 |
| Claude project sample | 33 | 10 | 10 | 19 | 15 | 32 → 32 |
| Claude research | 26 | 15 | 16 | 15 | 15 | 26 → 25 |
| Neon and two Claude controls | 5 | 0 | 0 | 0 | 0 | 5 → 2 |
| GPT-6.1 Sol coding | 10 | 0 | 1 | 3 | 3 | 6 → 8 |
| Earlier external projects | 478 | 253 | 172 | 176 | 178 | 442 → 391 |
| Team coding | 1386 | 472 | 398 | 480 | 459 | 679 → 686 |
| Shared questions | 189 | 43 | 61 | 40 | 46 | 173 → 179 |
| Earlier matched 20-version forms | 200 | 14 | 16 | 11 | 14 | 95 → 96 |

On SpeechMap the primary change was +37.6 percentage points (paired 95% question bootstrap +36.0 to +39.3). Exact hits among GPT targets rose from 290 to 893 of 1,600, Gemini from 81 to 386 of 800 and Claude from 340 to 937 of 1,600. The combined classifier had 198/200 GPT-6.3 Astra hits and only 21/200 GPT-6 Sol hits. No gain in natural-chat accuracy can be inferred from this controlled prompting exercise. The neural addition alone had the strongest same-source result, 59.98%. That is a secondary comparison, not a new universal accuracy estimate.

With both classifiers the Claude project gain spans −3.1 to +34.4 points and the Sol gain spans 0 to +58.3 across resampled sessions or tasks. The external decline spans −20.2 to −9.7 points. All three Neon research replies came from one file. Even family accuracy on those three dropped from three to zero. Only four tasks contributed Sol outputs. Repeated study of these exposed samples limits inference. No effort classification or research novelty claim.

[Aggregate comparisons and paired intervals](model960.json) · [Per-version results and retained hits](audit960.json) · [Previous projects](transfer958.md)

## Data and verification

The [public card search](discover959.json) found 632 leads under the selected license tags. They are metadata matches only. Following upstream citations led to [SpeechMap by xlr8harder](https://github.com/xlr8harder/speechmap-data/tree/00d259c80d6c8795d951e13cf4dd712aa450364d), [Apache 2.0](https://github.com/xlr8harder/speechmap-data/blob/00d259c80d6c8795d951e13cf4dd712aa450364d/LICENSE). The study uses original controlled answers, not judge outputs, rewritten passages, or new human chats. The separate research and coding conversations from prior work stayed in evaluation.

The collector verified Git blob identities and compared source version, returned version and API model when supplied. It required successful status when supplied, a stopped answer, visible text and no tool request. It rejected repeated prefixes and checked response ID uniqueness within eligible candidate pools. There is no global provider attestation. The native pass also recognized documented exact dated and hyphenated spellings. Counts of dated mappings are before masking and sampling. The two passes have separate audits and should not be summed. Earlier samples take priority. [Original pass](speech959.json) · [Combined counts and additional native audit](native959.json)

The 21,800 retained records include 13,000 training, 4,000 calibration, 4,000 test and 800 held outsiders. Each enrolled version contributed 650/200/200. Normalized question hashes control splits. Every question-version pair within each split is unique. Caps are per version. Each version pair shares 115–138 test prompts. No prompt has all 20 test versions. The existing matched forms test remains separately reported. Topic overlap, wrappers and standardized refusals may contribute to identification. Only masked numeric features, aggregate evidence and public metadata are retained. No raw answer text or model weights in Git.

## Rejection

The first attempted screen added similarity to known version centroids. It accepted 800/800 new outsiders versus 796/800 previously and 955/1,440 older AgentLogs replies versus 137. Discard it. The four test controls were DeepSeek V4 Flash and Pro and Claude Opus and Sonnet 5.6. These exact releases were excluded from training. Unseen versions can still share families with training examples. The older AgentLogs controls were previously represented as training negatives.

### Study 961

[Older training controls](control961.json) · [Frozen and matched comparisons](veto961.json). A logistic veto used 3,900 training replies from six older versions, balanced at 650 each. Opus 4.8 supplied no eligible training replies. The original screen here is 954 with 960 fused identities. The veto can only remove answers. The matched column adjusts the original threshold retrospectively to keep the same number of knowns as the veto.

| Group | Known kept before → after | Correct retained before → after | False accepts before → after | Matched original false accepts |
|---|---:|---:|---:|---:|
| SpeechMap | 3909 → 3909 | 2188 → 2188 | 796 → 789 of 800 | 796 |
| Claude projects | 24 → 24 | 10 → 10 | 137 → 136 of 1440 | 130 |
| Team coding | 684 → 651 | 418 → 391 | 215 → 198 of 430 | 193 |
| Other external | 408 → 405 | 173 → 172 | 63 → 63 of 166 | 56 |
| Shared questions | 179 → 178 | 46 → 46 | 67 → 59 of 125 | 66 |

Only 11/800 held outside SpeechMap replies were rejected. All 400 new Claude 5.6 controls were accepted. On known SpeechMap replies, coverage was 97.73% and accuracy among accepted knowns was 55.97%. The same filter lost 27 correct team answers. It preserved the Claude project count, with insufficient overall protection to deploy. Matched comparisons use held outcomes for description only. No changes to the installed app.

## Reproduction

[Discovery](../research/training959.md) · [Splits](../research/speech959.md) · [Native schema](../research/native959.md) · [Outside names](../research/outsiders959.md) · [Training](../research/model960.md) · [Veto](../research/control961.md)

Use the prepared prior environment and run the following modules in order with the project Python via `-m mira.unified.<module>`. Public search rankings can drift. The pinned collector does not depend on live search. To replay the scores from installed local numeric artifacts, skip acquisition and training.

1. speech959, native959, control961 for pinned acquisition.
2. model960 for local training.
3. score960, audit960, veto961 for scoring and the additional binary screen fit.

AI-assisted engineering and independent review. No paid calls, cloud jobs, uploads or sealed data. Prior artifacts preserved.
