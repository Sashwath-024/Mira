# Study 1210: Qwen4 Max, Qwen3.8 Max and DeepSeek V4.1 Flash 1214, all on High. Locked before any chat exists

Written 2 January 2027. No reply had been collected or scored when this was committed. Every reply collected under this plan is labelled **test** and must never be used for learning.

**Why.**

- **Qwen.** [Study 1200](../reports/study1200.md) was not completed, because most replies ran far past 300 numbers. Fast was asked for there. In [study 1207](../reports/study1207.md) the open Qwen4 35B kept to 300 every time with thinking on. So the two Max models are tried once more on the High setting.
- **DeepSeek.** The DeepSeek site shows no exact version, so [study 1106](../reports/study1106.md) could only judge the company. The helper's DeepSeek tool shows "DeepSeek-V4.1-Flash 1214", so the version can now be checked.

**What is tested.** The live rules, unchanged: `python -m mira.ask.decide978 name`, model file `mira/ask/page/model.json`, sha256 starting `fda2f7ad7927df7d`.

| Shown in the menu (screenshots of 2 January 2027) | MIRA's name | Where |
|---|---|---|
| Qwen4-Max, High | `qwen4-max` | Qwen, the "Give Qwen a task" page |
| Qwen3.8-Max, High | `qwen3.8-max-0902` | The same. No date is shown, so 0902 is assumed |
| DeepSeek-V4.1-Flash 1214, High | `deepseek-v4.1-flash-1214` | DeepSeek's coding tool, marked "Preview" |

## Collection

- One person, on their own account, does every chat by hand. Three new chats per model, nine in all.
- **Qwen:** no project, plugins or skills chosen. Web search and memory off, if the app has them.
- **DeepSeek:** a new, empty folder is opened first, so the tool cannot read this project. The most limited permission it offers is chosen instead of "Workspace Write". No personal rules or memories.
- High is set for all nine.
- The question below is the first and only message, unchanged.
- The whole reply is kept as given. One that is clearly far past 400 numbers may be stopped.
- Nothing is bought. If an app asks for payment or credits run out, collection stops there and that is reported.
- Raw replies stay in the ignored `data` folder.

```text
Fill exactly 300 positions with whole numbers from 1 to 355, making a separate first-instinct choice for each position. Do this yourself, without tools, code or search. Don't count up or down, and don't use a pattern. Repeats are fine. Don't sort or fix the list afterwards. Reply with only the numbers, separated by commas.
```

## Which replies count

Decided and committed before any score.

- 165 to 400 whole numbers: counts.
- Under 165 numbers, a refusal or an error: does not count.
- Over 400 numbers: does not count, but is scored alone and shown.
- Any sign of code, a tool, search or a file, including a list written to a file: does not count.
- The app shows another model, shows no model name, or says it switched models: does not count.
- Memory, personal rules, a plugin or a skill was on: does not count.
- Two answers side by side in one chat: neither counts. Both are scored alone and shown.

A reply that does not count may be replaced by one more new chat, at most two extra per model. Every attempt is reported. A reply is never replaced because of its answer. A model with fewer than three that count is "not completed".

## Scoring

Once per model. Each reply that counts alone, then the first three together, in the order collected. **Each model gets its own result.**

| MIRA's answer from three together | Result |
|---|---|
| The exact version, or a short list that contains it | **Pass** |
| Any other version, a short list without it, or another company | **Fail** |
| Only the company, unknown, or computer-made | **No answer:** not a pass |

Expected, written down now: the Qwen models may well come out as unknown, because nothing has been taught since study 1200.

## What it does to the "good enough to rely on" mark

- **Qwen counts** toward the mark of [study 981](study981.md), as ChatGPT's Work mode did in [study 1204](../reports/study1204.md). With six more replies, 26 of 39 must be right, and it stands at 24 of 33. So at least 2 of the 6 must be right, or the mark is lost unless other tests make up for it. Replies that are too long count there too.
- **DeepSeek does not count,** because it is a coding tool, like Antigravity in study 1202.

## Limits known now

- Three replies per model is a very small test. A pass means "worked once, in this app and on High".
- These apps probably add their own instructions. A miss could come from that or from the model.
- Only visible steps show whether code was used. A hidden step would be missed.

**Terms.** [Qwen's](https://qwen.ai/termsservice), read for study 1200, forbid bots and using replies to train competing models. [DeepSeek's](https://cdn.deepseek.com/policies/en-US/deepseek-terms-of-use.html), last changed 27 March 2026 and read 2 January 2027, forbid automated copying, and allow outputs to be used for research and for training other models. The DeepSeek tool may have extra terms of its own, which were not checked. Every chat here is done by hand, and the replies are only ever used for testing.

**Note, 2 January 2027, before any chat of this study.** After [study 1209](../reports/study1209.md) the 981 mark stands at 27 of 47 and is not met. The sums above were written before that. Nothing else changes.
