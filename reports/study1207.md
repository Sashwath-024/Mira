# Study 1207: teaching Ask mode the open Qwen4 35B, run on 31 December 2026

The [rules](../research/study1207.md) were locked before any reply existed. The Kaggle run finished in 98 minutes, cost nothing, and saved all 84 replies.

**Result: not completed.** Only 6 of the 12 test groups are complete, and the rules needed 9. So nothing was scored and nothing was taught. This says nothing yet about how well MIRA knows Qwen4 35B.

| Thinking | Use | Replies | Count | Cut off while still listing | Stopped, but over 400 numbers | Too few numbers |
|---|---|---|---|---|---|---|
| off | learn | 24 | 3 | 14 | 6 | 1 |
| off | test | 18 | 3 | 12 | 3 | 0 |
| on | learn | 24 | 24 | 0 | 0 | 0 |
| on | test | 18 | 18 | 0 | 0 | 0 |

Complete test groups: 0 of 6 with thinking off, 6 of 6 with thinking on.

These figures come from the run's own log, which shows only how many numbers each reply had and how it ended. The reply file itself has not been opened.

**What this shows**

- With thinking on, this copy of Qwen4 35B kept to the question every time: 41 replies had exactly 300 numbers and one had 301.
- With thinking off, it usually ran far past 300. Qwen's Max models did the same in the Qwen app in [study 1200](study1200.md), where Fast was asked for.

**What this does not show**

- Whether MIRA recognises Qwen, with or without teaching.
- Whether the Max models also keep to 300 with thinking on. That is a guess until someone checks.

**The replies now.** The 18 test replies with thinking on have not been looked at or scored. They must never be used for learning. The learning replies that count (24 with thinking on, 3 with it off) may be used for learning. Everything stays off GitHub.

**Next:** a new study with thinking on only, its own locked rules and new test settings. The thinking part of this run took about 25 minutes, so it should be short.
