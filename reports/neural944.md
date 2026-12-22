# Neural Lab • One anonymous reply

[Open Neural Lab](../Start%20MIRA%20Neural%20Lab.cmd) · [Reproduction](../docs/neural944.md) · [Full neural results](fingerprint944.json) · [Developer replay](pi945.json) · [Rejection](reject947.json) · [Stress tests](stress948.json)

**Decision** — keep this experimental. The network improved on a narrow developer sample. It still confused GPT releases, and the rejection model discarded many known answers from other sources. The existing Unified Lab remains the default. Paste one nonprivate answer, keeping formatting and leaving out the question, model or interface. The optional forced guess bypasses rejection. No online call, history, self-training or probability claim.

## What was collected

We processed 1,235 public research and software files and 641 distinct Pi project files, including prior sources. The first pass kept 1,463 masked prefixes. Checking 170 contributing files again removed 34 linked records whose common masking did not match. All retained Claude message records passed the additional boundary check. Twelve initial files were schema-incompatible. The Pi replay kept 1,636 replies before removing one overlapping prefix. The two collections yielded **3,064 distinct reply prefixes** from 54 contributing repositories, including 1,325 target replies and 1,739 outsiders. Several replies can come from one session. Totals include older studies. Of 1,429 in the first collection, 736 were outside the first 935 index, potentially seen in later studies. The 274 Pi files beyond the deduplicated earlier sample contributed 852 older replies and no target replies.

These are developer and research conversations, with some tool-assisted contexts. They do not measure general consumer chat. The evidence comes from final assistant message fields, linked provider records, or a unique completed Codex turn with matching context. Pinned digests verify the files. Neither a client record nor the publisher's account proves what server ran. Named open controls are grouped as outsiders only. No identity inference from anonymous routing. No effort prediction. We found one [GPT-6.2 Astra context-linked example](https://huggingface.co/datasets/mucahitrtn/repro-agent-traces-claude-codex), reserved for calibration. Seven GPT-6.2 Sol training examples came from [Ruo-ning](https://huggingface.co/datasets/Ruo-ning/neurips26-repro-traces). No usable Gemini reply survived this work collection. No new provider-attested consumer labels. The historical training panels still supply data for all 20 versions.

## Exact version from one answer before rejection

All contenders rank all 20 versions. Methods see no prompt or source. The linear and neural models share 3,157 training replies, features and weights. The original 931 had different training. The 526 real-work training replies included 519 Claude and seven GPT examples. Historical benchmark data supplied 2,631 more. For the initial gates, 172 of 215 calibration examples were Opus 5.5, 42 GPT-6.2 Sol, one Astra. No outside examples entered that training.

| Development set | Original 931 | Matched linear | Neural | Equal logit ensemble |
|---|---:|---:|---:|---:|
| Held research owners, five versions | unavailable | 290/478 | 316/478 | 332/478 |
| One developer, six versions | 15/106 | 68/106 | 70/106 | 69/106 |
| Seven shared developer questions, 13 versions | 17/189 | 20/189 | 21/189 | 20/189 |
| Forms, all 20 versions | 5/200 | 16/200 | 11/200 | 13/200 |
| Matched requested and served fields, three versions | 35/108 | 34/108 | 37/108 | 36/108 |
| Magazine pages | 10/190 | 19/190 | 8/190 | 11/190 |
| Meeting minutes | 8/171 | 9/171 | 9/171 | 9/171 |

One developer contributed 37 sessions with targets. Fable 5 alone accounted for 62/106. A constant Fable guess gets 58.5%. Neural top-1 was 66.0% overall, 63.5% giving each session equal weight and **35.3% giving each version equal weight**. The network got 54/62 Fable 5, 0/3 Fable 5.1, 13/15 Opus 5.5, 1/5 GPT-6 Astra, 0/10 GPT-6 Sol and 2/11 GPT-6.1 Sol. The family was right on 91/106, including 21 with a wrong version. All known examples came from previously reviewed files. The large difference from 931 mostly reflects changed training data and features. A two-answer lead over linear cannot establish neural superiority.

On held research sources, constant Opus scores 304/478. Neural got 316/478, 42.7% macro, 67.3% session mean and 458/478 family. The paired neural minus linear owner bootstrap interval was −5.5 to +7.4 percentage points with just two contributing owner groups. On the [shared questions](verification942.md), the model got 160/189 families but missed every GPT version. Five filtered known attempts count as misses. [All controlled results](structured946.json). A confidence gate rejected all 171 known meeting minutes. No selection on any sealed result.

## Detecting outsiders

The first confidence gate accepted 1,298/1,529 older Pi replies. We then froze a separate supervised rejection experiment. Each fold excludes one entire developer project, and calibrates on separate known sessions. All methods use the same frozen neural version prediction. These results use different calibration data from the initial gate. Wrong accepted names include both wrongly identified targets and outsiders.

| Pi screen | Known retained | Right among retained known | Outsiders accepted |
|---|---:|---:|---:|
| Neural probability | 73/106 | 58/73 | 1,295/1,529 |
| Neural centroid similarity | 78/106 | 58/78 | 892/1,529 |
| Original model confidence | 75/106 | 56/75 | 298/1,529 |
| Learned binary screen | 82/106 | 59/82 | 111/1,529 |

At retrospective equal coverage of 79 known replies the learned screen accepted 147 outsiders versus 393 for original confidence. Fold score scales can differ. This is a one-author development comparison. With 111 outsiders accepted, **59 of 193 total names issued were correct** at the observed prevalence. No general precision estimate follows.

Only four outsiders lacked their release in the corresponding fit. In a harder replay we removed each evaluated older version completely, in addition to holding out its project. The screens accepted 150/1,529 (9.8%, 13.0% averaging versions equally). Removing all older versions of the tested family raised this to 230/1,529. That latter test kept 60/80 Claude answers with 52 correct and 17/26 GPT answers with one correct. These stress tests use different fits per exclusion. No true-label routing is used by the app. No evidence of rejection quality on arbitrary unseen providers.

### The fixed screen shipped in Neural Lab

The lab uses the one full Pi development fit with its own calibration partition. The project folds above are research comparisons. The fixed model transferred as follows.

| External source | Known retained | Correct among retained known | Outsiders accepted |
|---|---:|---:|---:|
| Research and other publishers, excluding Pi author | 240/478 | 181/240 | 24/166 |
| Seven shared developer questions | 65/184 valid | 5/65 | 6/125 valid |

On the first external set 14/139 unfamiliar outsider IDs' replies passed. On the shared questions 5/80 passed. Ownership and membership are strongly confounded on the former. The old 931 score was unavailable there because the raw replies were discarded. The fixed screen lost almost half of known research answers. The benchmark exact score among retained known answers was only 7.7%. This rules out any broad rollout.

## What would change the decision

Collect different versions answering comparable tasks through the same clients from multiple owners, prioritizing GPT and Gemini. Require comparable known and unknown examples within each publisher before trusting rejection. Replicate on entirely new owners with at least two versions each, measuring macro accuracy, known retention, false accepts and correct names per total prediction. The current data cannot separate model identity from app, date, project or topic reliably. Keep the simpler model as a live comparator.
