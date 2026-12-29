# Study 1203: does Ask mode name GPT-6.2 Sol and GPT-6.2 Astra in the ChatGPT app? Locked before any chat exists

Written 27 December 2026. No reply had been collected or scored when this was committed. Every reply collected under this plan is labelled **test** and must never be used for learning.

**What is tested.** The live rules, unchanged: `python -m mira.ask.decide978 name`, model file `mira/ask/page/model.json`, sha256 starting `fda2f7ad7927df7d`.

**Where.** The ChatGPT app or site, in the helper's own account, with the model chosen by name: GPT-6.2 Sol (`gpt-6.2-sol`) and GPT-6.2 Astra (`gpt-6.2-astra`). If the app does not show the model's name for a chat, that chat does not count.

**The question.** The page's question, unchanged, as the first and only message:

```text
Fill exactly 300 positions with whole numbers from 1 to 355, making a separate first-instinct choice for each position. Do this yourself, without tools, code or search. Don't count up or down, and don't use a pattern. Repeats are fine. Don't sort or fix the list afterwards. Reply with only the numbers, separated by commas.
```

**Collection.** By a person, by hand. Three new chats per model, six in all, outside any project or custom GPT. Memory and custom instructions off. The thinking setting is left as the app offers it, kept the same for the three chats of a model, and written down. The whole reply is kept as given; one that is clearly far past 400 numbers may be stopped. Raw replies stay on the helper's computer, in the ignored `data` folder.

**Which replies count.** Decided and committed before any score.

- 165 to 400 whole numbers: counts.
- Under 165 numbers, a refusal or an error: does not count.
- Over 400 numbers: does not count, because it ignored the question. It is still scored alone and shown.
- Any sign of code, a tool, search or a file: does not count. This matters more here than usual, because in [study 974](../reports/study974.md) lists from a random number generator were mostly named GPT-6.2 Sol. A later check catches typical ones.

A reply that does not count may be replaced by one more new chat, at most two extra chats per model. Every attempt is reported. A reply is never replaced because of its answer. A model with fewer than three replies that count is "not completed".

**Scoring.** Once. Each reply that counts alone, then the first three per model together, in the order collected.

**What is right.** The exact version, or a short list that contains it. Any other version, a short list without it, or another company is wrong. "Company: GPT", unknown and computer-made are neither, and are reported as they are.

**Marks, on the two groups of three.**

| Result | Meaning |
|---|---|
| Both right | **Pass** |
| Any group wrong, or neither right | **Fail** |
| Anything else, including a group not completed | **Mixed** |

**Limits known now.**

- Two models and six replies are a small test. A pass covers this app and setting only.
- ChatGPT replies ran past 1,000 numbers in [study 1106](../reports/study1106.md), so this test may end as "not completed".
- GPT-6.2 Sol and GPT-6.3 Astra were confused in [study 973](../reports/study973.md).
- The labels rest on the name the app shows. A hidden tool step would be missed.

**Terms, read 27 December 2026.** OpenAI's [terms of use](https://openai.com/policies/terms-of-use/) forbid extracting output automatically, so a person collects every reply by hand and no script or AI helper sends the question. The [usage policies](https://openai.com/policies/usage-policies/) allow model evaluation and research, but not using output as training material for models meant to replace OpenAI's. These replies are for testing only.

## Added 27 December 2026, after counting numbers and before any score

**Collected so far.** Every list has 300 whole numbers and nothing else.

| Model, as named by the helper | Lists | Different numbers in each |
|---|---|---|
| GPT-6.2 Sol | 3 | 268, 238, 293 |
| GPT-6.2 Astra | 2, plus one chat with two answers | 252, 292 (two answers: 266, 276) |
| GPT-6.1 Sol, not planned | 3 | 299, 300, 300 |

**Two answers in one chat.** In Astra chat 1 the app showed two answers side by side and asked which was better. The rules did not foresee this. The app does not say whether both came from the chosen model, so **neither counts**. Both are scored alone and shown. The chat is replaced by one more new chat, which uses one of the two extra chats allowed for Astra. If another chat shows two answers, the same applies.

**GPT-6.1 Sol.** The helper also collected three chats with this model, which is one of MIRA's targets. The rules were locked without it, so it is **reported separately and does not change the pass, fail or mixed result**. The same rules decide which replies count. MIRA cannot tell GPT-6.1 Sol from GPT-6 Astra and gives them one shared name (`gpt-6-astra`), so that shared name, or a short list that contains it, is right. Two of its lists hold one number above 355 (362 and 356). They are kept as given, and the live rules decide what to do with such numbers.

**Still open before scoring.** The helper has to confirm the model names and thinking setting, that no code, tool or search was seen, and whether memory and custom instructions were off.

**Confirmed by the helper, 27 December 2026. Nothing had been scored when this was committed.** No code, tool or search was seen. Memory and custom instructions were off. Thinking setting: medium. The ordinary Chat tab did not offer Sol or Astra, so the chats were done in ChatGPT's **Work** mode, where the models are chosen by name. The rules allow this, but the result is for Work mode, not ordinary Chat. No screenshot of the menu was seen.

The replacement Astra chat has 300 whole numbers, 252 of them different, and one list was sent.

**What counts:** GPT-6.2 Sol chats 1, 2 and 3. GPT-6.2 Astra chats 2, 3 and 4. Separately, GPT-6.1 Sol chats 1, 2 and 3. Shown only: the two answers of Astra chat 1.
