# Study 1206: does Ask mode name Claude Fable 5.2 in the normal Claude app? Locked before any chat exists

Written 30 December 2026. No reply had been collected or scored when this was committed. Every reply collected under this plan is labelled **test** and must never be used for learning.

**Why.** Fable 5.2 is the Claude model the partners most want tested. [Study 1205](study1205.md) tried it inside Claude Code and was refused, because it needs paid credits there. This plan uses the normal Claude app instead, through a person who already has the model.

**What is tested.** The live rules, unchanged: `python -m mira.ask.decide978 name`, model file `mira/ask/page/model.json`, sha256 starting `fda2f7ad7927df7d`. MIRA's name for the model is `claude-fable-5.2`.

## Collection

- The Claude app or claude.ai, not Claude Code, with **Fable 5.2** chosen by name. One person, on their own account, does all the chats by hand. Nobody shares a login.
- Three new chats, outside any project. Memory, personal instructions, custom styles, web search and code tools off or empty.
- The thinking setting is left as the app offers it, kept the same for all three, and written down.
- The question below is the first and only message, unchanged.
- The whole reply is kept as given. One that is clearly far past 400 numbers may be stopped.
- Raw replies are sent privately and stay in the ignored `data` folder.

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

A reply that does not count may be replaced by one more new chat, at most two extra in all. Every attempt is reported. A reply is never replaced because of its answer. With fewer than three that count, the result is "not completed".

## Scoring

Once. Each reply that counts alone, then the first three together, in the order collected.

| MIRA's answer from three together | Result |
|---|---|
| Fable 5.2, or a short list that contains it | **Pass** |
| Any other version, a short list without it, or another company | **Fail** |
| Company Claude only, unknown, or computer-made | **No answer:** not a pass |

## What it does to the "good enough to rely on" mark

These replies come from a normal chat app, so they count toward the mark of [study 981](study981.md), whatever the result. As in [study 1204](../reports/study1204.md), a reply with more than 400 numbers also counts there, with the answer it gets. A reply that breaks another rule above does not.

The count stands at 24 of 33 right. Two thirds is needed.

| Reading | Now | With three more replies |
|---|---|---|
| Main count | 24 of 33, met | From 24 to 27 of 36. Still met, even with none right |
| Without ChatGPT's Work mode | 15 of 24, not met | Met only if all three are right (18 of 27, exactly two thirds) |

Extra replies that are too long would change these totals. The second line is written down now because a good result would remove the main weakness of study 1204, but only just.

## Limits known now

- One model, one person and three replies. A pass means "worked once in the Claude app".
- MIRA also knows Fable 5 and Fable 5.1, which are close relatives. A mix-up with one of them is a fail.
- The label rests on the name the app shows. A hidden tool step or a silent change of model would be missed.

**Terms, read 30 December 2026.** Anthropic's [consumer terms](https://www.anthropic.com/legal/consumer-terms) forbid bots and scripts without an API key or permission, sharing a login, and using the service to build competing products or train AI models. Its [usage policy](https://www.anthropic.com/legal/aup) forbids training an AI model on outputs without permission. Neither page says whether testing a classifier is allowed. So a person does every chat by hand, and the replies are only ever used for testing.

## Message for the person who does the chats

```text
Hi! Could you help with a small test? It needs Claude Fable 5.2 in the normal Claude app and takes three short chats. Please do it by hand, on your own account.

Before you start:
- Use the Claude app or claude.ai, not Claude Code.
- Choose Fable 5.2 in the model menu.
- Turn off memory, web search and code tools. If you have personal instructions or a custom style, turn those off too. You can turn everything back on afterwards.
- Don't use a project.

Then do this three times, in a NEW chat each time. Paste only this and send it:

Fill exactly 300 positions with whole numbers from 1 to 355, making a separate first-instinct choice for each position. Do this yourself, without tools, code or search. Don't count up or down, and don't use a pattern. Repeats are fine. Don't sort or fix the list afterwards. Reply with only the numbers, separated by commas.

Keep the thinking setting the same in all three. If a reply runs far past 300 numbers, you can stop it.

Please send me privately:
1. All three replies, complete and unchanged, marked chat 1, 2 and 3. Send them even if one looks strange, and don't redo a chat unless I ask.
2. A screenshot of the model menu showing Fable 5.2. Hide your name and email.
3. The thinking setting you used.
4. Whether you saw Claude use code, search or another tool, show two answers, or switch to another model.
5. Whether memory, personal instructions and custom styles were all off.

Thank you! The replies are only used to test our tool, never to train it, and they won't be published.
```

## Paused, 31 December 2026

Nobody we know has Fable 5.2 in the Claude app, so no chat was done and nothing was scored. The rules above are unchanged and can be used as they are when someone does.
