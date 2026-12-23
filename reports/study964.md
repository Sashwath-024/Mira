# 962–964 • 32 models, a second publisher and a rebuilt unknown check

23 December 2026. $0 spent, everything trained on one laptop. Plans: [962](../research/study962.md), [963](../research/study963.md), [964](../research/study964.md). Code, comparisons and writing were AI-assisted.

**Result.** The system now covers 32 releases. It is much better on publishers it trained with and at rejecting unlisted releases there. It does not yet work on unfamiliar kinds of writing. The installed default stays unchanged.

## System

An equal mix of a hashed-feature network (3 seeds) and a fine-tuned ModernBERT encoder, chosen on calibration questions. A boosted-tree check then accepts or rejects. Training uses SpeechMap, BullshitBench and older MIRA banks.

## Exact version on new questions

| Test | Correct | Family correct | 20 older labels: now | 960 | 954 |
|---|---:|---:|---:|---:|---:|
| SpeechMap (trained publisher) | 7,787/9,799 | 9,424 | 4,619/6,148 | 3,393 | 1,070 |
| BullshitBench (trained publisher) | 969/1,492 | 1,359 | 784/1,205 | 447 | 270 |
| Team coding (trained publisher) | 740/1,196 | 768 | 481/876 | 459 | 472 |
| Same forms, all 20 versions | 26/200 | 110 | 26/200 | 14 | 14 |
| Research replies | 18/26 | 26 | 18/26 | 15 | 15 |
| AgentLogs coding | 5/33 | 27 | 5/33 | 15 | 10 |
| GPT-6.1 Sol coding | 0/10 | 3 | 0/10 | 3 | 0 |
| Yale physics (never trained) | 1,103/4,098 | 1,616 | 191/3,067 | 37 | 16 |

**The physics figure is not real skill.** The set has four listed models with about 1,000 replies each. The system calls most replies DeepSeek V4.1 Flash, which earns 912/1,031 on DeepSeek and 191/3,067 on the three GPT models. Always answering DeepSeek would score 1,031/4,098.

Team coding counts leave out 794 test turns that have no recoverable text. They are not comparable with the 1,386-turn totals in earlier reports.

## Unlisted models wrongly given a known name

**Correction, later on 23 December.** The 964 rule was fitted with BullshitBench calibration replies that included held releases, contrary to the plan. Five of the eight confirmation releases were among them, with 128 replies: Grok 4.5, GLM 5.2, DeepSeek V4 Flash 0731, Muse Ember and Hy4 Flash. A rule refitted without any held release accepts 247/2,409 confirmation replies instead of 239, so the conclusion stands. That refit was made after the confirmation result was known. The held-release rows below use the original rule.

The new rule and cut were fitted on calibration rows. The last row was downloaded after the rule was committed and scored once.

| Outside replies | 963 rule | 964 rule |
|---|---:|---:|
| Five new families, SpeechMap | 1,157/1,326 | 358/1,326 |
| Seven sibling releases, SpeechMap | 1,208/2,151 | 345/2,151 |
| Held releases, BullshitBench | 387/792 | 247/792 |
| Other unlisted, BullshitBench | 549/4,511 | 362/4,511 |
| Muse Wonder, team coding | 84/110 | **105/110** |
| Older versions, AgentLogs | 45/1,440 | **860/1,440** |
| Qwen 3.8 27B, Yale | 501/1,017 | **589/1,017** |
| **Confirmation: eight releases, SpeechMap** | **1,160/2,409** | **239/2,409** |

Known replies kept by the 964 rule: SpeechMap 8,607/9,799 (6,850 correct), BullshitBench 1,355/1,492 (886), team 1,171/1,196 (730). The gain holds for new releases from a familiar publisher. On coding and physics the rule is worse than before.

Confirmation by release: Nova Premier 0/284, DeepSeek V4 Flash 0731 1/313, Muse Ember 31/262, Mistral 5 Flash 108/312, Qwen 3.7 Plus 6/323, Hy4 Flash 74/313, Grok 4.5 0/290, GLM 5.2 19/312. All eight are now exposed.

## What limits it

- **Near twins.** On SpeechMap, GPT-6 Astra is usually called GPT-6.1 Sol (214/315), and Gemini 4 Hydrogen and Neon are often called Helium. The two dated DeepSeek updates are swapped in about a quarter to a third of replies.
- **Unfamiliar writing.** Coding agents and physics fall far below the trained publishers.
- **Label strength.** BullshitBench records the requested model only. Seven of the 32 labels have no replies there.
- **Reused tests.** Every test except the confirmation row was read during 962 or 963. Treat those rows as development evidence.

## Reproduce

`python -m mira.unified.<name>` in order: `collect962`, `bank962`, `collect963`, `yale963`, `texts963`, `train962 --bench`, `encoder963`, `score963 --fresh`, `reject964`, then the `--confirm` forms of `collect962`, `bank962` and `reject964`. The encoder needs the GPU build of torch. Aggregates: [score963.json](score963.json), [reject964.json](reject964.json).
