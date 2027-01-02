# Study 1208: teach Ask mode the open Qwen4 35B, thinking on only. Locked before any reply exists

Written 2 January 2027. No reply of this study had been made or scored when this was committed.

**Why.** [Study 1207](../reports/study1207.md) was not completed: with thinking off, Qwen ran far past 300 numbers. With thinking on, all 42 replies counted. This study asks the same thing with thinking on only, in new settings. That choice was made after seeing how long the 1207 replies were, but before seeing any of their numbers or any score.

The source, its Apache 2.0 licence and the cost ($0) are as in [study 1207](study1207.md).

## Collection

`mira/ask/kaggle1208.py`, unchanged from this commit, in a private Kaggle notebook with GPU T4 x2. It trains nothing. The model file and llama.cpp are fixed to exact versions.

| Use | Settings (instructions given before the question) | Replies each | Replies |
|---|---|---|---|
| **test** | 12 new | 3 | 36, in 12 groups of three |
| **learn** | 12 other new ones | 2 | 24 |
| **learn**, already made in study 1207 | its 12 learning settings, thinking on | 2 | 24 |

The script fixes each reply's use before it exists. No setting is in both, and none of the new ones was used in study 1207. If the script has to be repaired to run at all, the repair is noted here before anything is scored. Raw replies stay private.

**Left out.** The three thinking-off learning replies of 1207 that counted, because they are the few that happened to stop. Also its 18 unopened thinking-on test replies: they are not scored here and must never be used for learning.

## Which replies count

165 to 400 whole numbers and a normal finish. Anything else does not count, is not replaced, and is reported. A test group needs all three of its replies. If fewer than 9 of the 12 groups are complete, the result is "not completed". If the 1207 replies cannot be recovered, teaching uses the 24 new learning replies alone, and the report says so.

## Scoring

Right is `qwen4-35b-a3b`, or a short list that contains it.

**Step 1. The live rules**, unchanged (model file sha256 starting `fda2f7ad7927df7d`), once on every complete test group. If 90% or more are right, teaching is not needed. The study stops there and says so.

**Step 2. The taught rules.** Only if step 1 is under 90%. The learning lists are added with `enroll985.py`, all under one app name, "own copy, thinking on". Its rule then repeats them until they weigh half as much as the model's older lists, as [study 982](../reports/study982.md) found best. (Study 1207 planned one app per setting. With two lists each, that rule would never have given them extra weight.) Then the same test groups are scored once more. The cut-offs stay as they are.

| Test groups after teaching | Result |
|---|---|
| 75% or more right, at least 20 points above step 1, no more wrong names than before, and the harm check passed | **Pass:** propose the taught rules for the page |
| Under 60% right, or less than 5 points above step 1 | **Fail:** do not use them |
| Anything else | **Unclear:** do not change the page |

**Harm check.** In the practice runs of study 1100 (`taught1100.py`), no other company may lose more than 1 point of right answers with three replies, or gain more than 0.5 points of wrong names.

## Limits known now

- **This is about Qwen4 35B with thinking on only.** It cannot show anything about thinking off, Qwen4 Max or Qwen3.8 Max.
- With 12 groups, one group is worth 8 points, so the result is rough.
- The 4-bit copy is slightly simplified. Its favourite numbers may differ from the full model's.
- Learning and test replies come from the same copy on the same computer. A pass means "works in new settings of this copy", not "works in the Qwen app". It does not count toward the mark of [study 981](study981.md).
- Step 2 needs the full training table. The Kimi lists added by hand are with the owner, so the final version for the page has to be built there.
