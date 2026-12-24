# Study 987: one small language model per company, for ordinary replies

24 December 2026. $0. [Plan](../research/study987.md) locked before scoring; numbers in `score987.json`.

**Result.** Little gain. On a new publisher the count-based company models are no better alone than the usual classifier. Mixed in, they pass the locked bar, but a control I added afterwards shows that much of that gain comes from something simpler.

Company right, averaged over companies (six on new questions, five on the new publisher, which has no GPT):

| Method | New questions | New publisher | New publisher, marks removed |
|---|---|---|---|
| A: usual classifier | 75% | 41% | 42% |
| B: company models, characters | 57% | 32% | 30% |
| C: company models, words | 61% | 42% | 40% |
| D: all three mixed on 15 fresh questions | 77% | **49%** | **49%** |
| Control: A alone, refitted on the same 15 questions | 77% | 45% | 48% |

- D beats A on the new publisher by 8 points (95% range 5 to 11), over the 5-point bar. Against the control it is 4 points (2 to 7), and with headings, bold and bullets removed, 1 point (-1 to 2). Copied app replies lose those marks, so the last figure is the relevant one.
- **What to take from it:** refit the final company scores on questions the classifier was not trained on, with companies weighted equally. That is cheap and gives most of the gain.
- As a filter for outside models it is weak. Keeping 90% of known replies at home, D keeps 61% of known and 44% of outside replies on the new publisher.

**Not in the plan: more replies, and naming two companies.** Control scores, one model's replies averaged:

| Replies | New questions, right | New publisher, right | New publisher, in top two |
|---|---|---|---|
| 1 | 76% | 44% | 70% |
| 3 | 88% | 42% | 77% |
| 10 | 93% | 40% | 84% |

At home, more replies help a lot. In a new place Claude and Gemini rise to about 98%, but DeepSeek falls from 16% to 0%, Kimi from 10% to 0% and Qwen from 34% to 2%. The error leans one way, mostly towards Claude, so averaging makes MIRA surer of the wrong company. Examples from more places are needed, not more replies. Naming two companies is more honest when the place is new.

**Limits.** One new publisher with a narrow topic, no GPT, and one version each for DeepSeek, Kimi and Qwen. The new publisher has now been looked at several times and is no longer a clean test. Training was limited to about 1.9 million characters per company. A small neural language model, as other teams use, was not tried here because the training library is not installed; this result doesn't rule it out.

**Sources.** BullshitBench (MIT), Peter Gostev. DeseretBench contributors, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), scored only.
