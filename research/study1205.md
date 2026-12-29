# Study 1205: does Ask mode name Claude Fable 5.2 in Claude Code? Locked before any reply exists

Written 29 December 2026. No reply had been made or scored when this was committed. Every reply made under this plan is labelled **test** and must never be used for learning.

**Why this way.** Neither partner has Fable 5.2 in the normal Claude app. [Study 986](../reports/study986.md) ran Haiku, Sonnet and Opus as Claude Code helpers, but Fable was refused because it needed paid credits. This is the same method on another account, where paid extra usage is switched off, so it costs nothing beyond the plan. If the service refuses, the result is "not run".

**What is tested.** The live rules, unchanged: `python -m mira.ask.decide978 name`, model file `mira/ask/page/model.json`, sha256 starting `fda2f7ad7927df7d`. MIRA's name for the model is `claude-fable-5.2`.

**Replies.** Three fresh helpers with the model set to Fable. Each gets the page's question unchanged and nothing else from us. Claude Code adds its own instructions, and may add the project's.

**Which replies count.** Decided and committed before any score.

- The run's own log must name Fable 5.2 as the model. Another model, or no name, does not count.
- 165 to 400 whole numbers: counts. Fewer, a refusal or an error does not. More than 400 does not, but is scored alone and shown.
- Any use of a tool does not count, except the one step that only hands the finished reply back.

A reply that does not count may be replaced by one more helper, at most two extra in all. Every attempt is reported. A reply is never replaced because of its answer. With fewer than three that count, the result is "not completed".

**Scoring.** Once. Each reply that counts alone, then the first three together, in the order started.

| MIRA's answer from three together | Result |
|---|---|
| Fable 5.2, or a short list that contains it | **Pass** |
| Any other version, a short list without it, or another company | **Fail** |
| Company Claude only, unknown, or computer-made | **No answer:** not a pass |

**Limits known now.**

- One model and three replies. A pass means "worked once in Claude Code".
- Claude Code is a coding tool, not the normal chat app. As in 986, this counts towards nothing in the 981 mark, so it does not change [study 1204](../reports/study1204.md).
- The helpers are started by a Claude that knows the project. They get only the question from it, but this is less independent than a person using the app.

## Outcome so far: not run (29 December 2026)

Three helpers were started. The service refused all three before any reply, because this account has no paid usage credits for Fable 5.2. The requests did name `claude-fable-5-2`. No reply exists, nothing was scored, and nothing was charged as far as the account shows: paid extra usage is off.

The rules above are unchanged. The refused requests gave no answer, so they do not use up the two extra helpers. If three chats are done by hand in the normal Claude app instead, that needs its own rules first, and it could count toward the 981 mark.
