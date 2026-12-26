# Study 1200: fair test of Ask mode on Qwen, locked before any chat exists

Written 25 December 2026. No Qwen test reply had been collected or scored when this was committed. Every reply collected under this plan is labelled **test** and must never be used for learning.

**What is tested.** The live rules, unchanged: `python -m mira.ask.decide978 name`, model file `mira/ask/page/model.json`, sha256 starting `fda2f7ad7927df7d`.

**Where.** The official site chat.qwen.ai, free account, Chat tab, Model Comparison off, web search and other tools off. Setting: Fast. The helper confirms the model name and setting shown in each chat.

| Name shown on the site | MIRA's name for it | Note |
|---|---|---|
| Qwen4-Max | `qwen4-max` | |
| Qwen3.8-Max | `qwen3.8-max-0902` | The site shows no date, so the 0902 version is assumed, not confirmed |

Qwen4 35B was not seen in the menu, so it is not tested. The other Qwen models there are not among the 32 targets.

**Collection.** Three new chats per model, six in all, with the page's question pasted unchanged as the first and only message. The whole reply is kept as given. Raw replies stay on the helper's computer, in the ignored `data` folder.

**Which replies count.** Whole numbers are counted before any score.

- 165 to 400 numbers: counts.
- Under 165 numbers, a refusal or an error: does not count.
- Over 400 numbers: does not count, because it ignored the question. Study 1106 showed such replies cannot be trusted. It is still scored and shown.
- A reply that says it used code or a tool does not count.

Each reply that does not count may be replaced by one more new chat, at most two extra chats per model. Every attempt is reported. A reply is never replaced because of its answer. If a model still has fewer than three replies that count, its group is "not completed".

**Scoring.** Once. Each reply that counts alone, then the first three together, in the order collected.

**What is right.** The exact version, or a short list that contains it. "Company: Qwen" is reported separately and is not right. Any other version or company is wrong. Unknown and random are neither.

**Marks, on the three-reply groups.**

- *Pass:* both groups right.
- *Fail:* any group gets a wrong name, or neither is right.
- *Mixed:* anything else, including a group that was not completed.

**Limits known now.** Two models and six replies are a small test. A pass would show that Qwen can work in this app and setting, not that it is reliable. It says nothing about Thinking mode or Qwen4 35B. If Qwen3.8-Max comes out wrong, the site may be serving another version; that gets a note, not a correction.

**Note, 25 December 2026, before any reply was collected.** The [Qwen terms](https://qwen.ai/termsservice) forbid bots and "extracting data or outputting content through automated or programmatic means". So a person collects every reply by hand in the normal chat. No script or AI helper sends the question or copies the answer. The terms also forbid using replies to develop or train competing AI models, which is one more reason these replies are for testing only.

**Collection log, 26 December 2026. Nothing has been scored.** First three chats per model, numbers counted only:

| Model | Chat 1 | Chat 2 | Chat 3 |
|---|---|---|---|
| Qwen4-Max | over 7,400, still running when copied | over 7,700, still running when copied | **368, counts** |
| Qwen3.8-Max | over 800, still running when copied | **297, counts** | 671 |

Four of six ignored the 300-number limit. Under the rules above each model gets its two extra chats, which is the most allowed. If either model still has fewer than three replies that count, its group is "not completed" and no more chats are added. The helper has still to confirm that every chat was on Fast.

**Closed, 26 December 2026, before any score.** The helper is not adding the optional extra chats. Both three-reply groups are therefore "not completed", so the result cannot be a pass. The two replies that count are scored alone, once. The four long ones are scored alone and shown, but not counted. Nothing is scored as a group. The helper did not confirm the Fast setting or that web search was off.
