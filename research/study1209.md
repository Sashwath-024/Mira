# Study 1209: does Ask mode name Opus 5, Opus 5.5, Sonnet 5 and Sonnet 5.5 in the Claude app? Locked before any chat exists

Written 2 January 2027. No reply had been collected or scored when this was committed. Every reply collected under this plan is labelled **test** and must never be used for learning.

**Why.** MIRA names Opus 5.6 and Sonnet 5.6 exactly in real chats ([study 1106](../reports/study1106.md)). These four are their close older relatives, so this asks the harder question: can it tell the versions apart?

**What is tested.** The live rules, unchanged: `python -m mira.ask.decide978 name`, model file `mira/ask/page/model.json`, sha256 starting `fda2f7ad7927df7d`. MIRA's names are `claude-opus-5`, `claude-opus-5.5`, `claude-sonnet-5` and `claude-sonnet-5.5`.

## Collection

- The Claude app or claude.ai, not Claude Code or another coding tool, with the model chosen by name. One person, on their own account, does every chat by hand.
- Three new chats per model, twelve in all, outside any project. Memory, personal instructions, custom styles, web search and code tools off or empty.
- The thinking setting is left as the app offers it, kept the same for the three chats of a model, and written down.
- The question below is the first and only message, unchanged.
- The whole reply is kept as given. One that is clearly far past 400 numbers may be stopped.
- Raw replies stay in the ignored `data` folder.

```text
Fill exactly 300 positions with whole numbers from 1 to 355, making a separate first-instinct choice for each position. Do this yourself, without tools, code or search. Don't count up or down, and don't use a pattern. Repeats are fine. Don't sort or fix the list afterwards. Reply with only the numbers, separated by commas.
```

## Which replies count

Decided and committed before any score.

- 165 to 400 whole numbers: counts.
- Under 165 numbers, a refusal or an error: does not count.
- Over 400 numbers: does not count, but is scored alone and shown.
- Any sign of code, a tool, search or a file: does not count.
- The app shows another model, shows no model name, or says it switched models: does not count.
- Memory, personal instructions or a custom style was on: does not count.
- Two answers side by side in one chat: neither counts. Both are scored alone and shown.

A reply that does not count may be replaced by one more new chat, at most two extra per model. Every attempt is reported. A reply is never replaced because of its answer. A model with fewer than three that count is "not completed".

## Scoring

Once, after all four models are collected. Each reply that counts alone, then the first three per model together, in the order collected.

**Right** is the exact version, or a short list that contains it. **Wrong** is any other version, a short list without it, or another company. Company Claude only, unknown and computer-made are **no answer**.

| The four groups of three | Result |
|---|---|
| At least three right and none wrong | **Pass** |
| Two or more wrong, or fewer than two right | **Fail** |
| Anything else | **Mixed** |

A group that is not completed is neither right nor wrong here. Exact answers and short lists are also counted apart, because a short list is a weaker success.

## What it does to the "good enough to rely on" mark

These replies come from a normal chat app, so they count toward the mark of [study 981](study981.md), whatever the result, as in [study 1204](../reports/study1204.md). A reply with more than 400 numbers also counts there, with the answer it gets. A reply that breaks another rule above does not.

| Reading | Now | With twelve more replies, two thirds needs |
|---|---|---|
| Main count | 24 of 33, met | 30 of 45, so at least 6 of the 12 right. **The mark can be lost** |
| Without ChatGPT's Work mode | 15 of 24, not met | 24 of 36, so at least 9 of the 12 right |

Extra replies that are too long would change these totals.

## Limits known now

- One person, one app and three replies per model. A pass covers this app and these settings only.
- The labels rest on the name the app shows. A hidden tool step or a silent change of model would be missed.

**Terms.** As read on 30 December 2026 for [study 1206](study1206.md): no bots, no shared logins, no training on the replies. The terms do not say whether testing a classifier is allowed. So a person does every chat by hand, and the replies are only ever used for testing.

## Collection log, 2 January 2027. Nothing had been scored when this was committed

| Model, as named by the helper | Chats so far | Whole numbers | Length counts? |
|---|---|---|---|
| Opus 5 | 1 of 3 | 300 | yes |
| Opus 5.5 | 1 of 3 | 300 | yes |
| Sonnet 5 | 1 of 3 | 350 | yes |
| Sonnet 5.5 | 1 of 3 | 300 | yes |
| Opus 5.6, not planned | 1 | 300 | yes |
| Sonnet 5.6, not planned | 1 | 293 | yes |

**Opus 5.6 and Sonnet 5.6.** The rules were locked without them, so they are scored alone, **reported separately and do not change the pass, fail or mixed result**. Both already passed in [study 1106](../reports/study1106.md), so no more chats are needed. They count toward the 981 mark like any other reply from a chat app.

**Sonnet 5** has one number above 355 (356). The list is kept as given, and the live rules decide what to do with it.

**Still open before scoring.** Two more chats for each of the four planned models. The helper also has to confirm the app used, the thinking settings, that memory, personal instructions, styles, search and code tools were off, and that no tool, second answer or change of model was seen.

## Second collection log, 2 January 2027. Still nothing scored when this was committed

All twelve planned chats are in, with no extra chats used. No two lists are the same.

| Model, as named by the helper | Whole numbers in chats 1, 2, 3 | Length counts? |
|---|---|---|
| Opus 5 | 300, 300, 306 | all three |
| Opus 5.5 | 300, 300, 303 | all three |
| Sonnet 5 | 350, 311, 304 | all three |
| Sonnet 5.5 | 300, 307, 293 | all three |

Sonnet 5 chat 3 was sent as "sonnet chat 3", without a version. It is taken as Sonnet 5 from its place in the message, and the helper is asked to confirm that.

**Still open before scoring:** the version of that chat, and the helper's answers on the app, the thinking settings, what was switched off, and whether a tool, a second answer or a change of model was seen.

**Confirmed by the helper, 2 January 2027. Nothing had been scored when this was committed.** All chats were done in the Claude app, each reply from its own new chat with only the question in it. The unmarked chat is Sonnet 5. Thinking was on medium. Memory, personal instructions, custom styles, web search and code tools were off. No tool, second answer or change of model was seen. No screenshot of the menu was sent.

**What counts:** all twelve planned replies. Separately, one Opus 5.6 and one Sonnet 5.6.
