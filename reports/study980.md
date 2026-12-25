# Study 980: what to expect in an app MIRA has not seen

The live rules (979) scored on ways of reaching an AI that were left out of training completely: 47 hidden routes, one at a time. Practice result; numbers in [routes980.json](routes980.json).

| Replies | Exact right | Short list right | Company right | Wrong name | Unknown |
|---|---|---|---|---|---|
| 1 | 54.5 | 13.8 | 5.1 | 4.2 | 21.9 |
| 3 | 64.3 | 11.6 | 5.7 | 3.3 | 14.7 |

So a new app costs about 15 points of right answers against the 91% in ordinary practice runs, and most of the loss is "unknown". This is the fairer guide for real chats. By company with three replies, right version or short list: Gemini 90%, GPT 90%, DeepSeek 65% (13% wrong), Claude 60%, Qwen 33%, Kimi 30%.

**Short replies fail safely.** Three replies cut to 170 numbers still give the right version or short list for 84% (92% at full length, long lists only), and one reply cut to 170 for 62% (79%). The loss goes mostly to "unknown".

**Tried, no gain.**

- Teaching the scores to ignore differences between routes, at four strengths.
- More shrinkage.
- Logistic regression, number-frequency likelihoods, tree ensembles and mixtures of these for look-alike versions. Mixing in logistic regression moved results by a point either way.

These lists have little more to give. New examples from real apps would help most.
