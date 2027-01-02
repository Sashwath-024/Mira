# Study 1207: teach Ask mode the open Qwen4 35B, in many settings. Locked before any reply exists

Written 31 December 2026. No reply had been made or scored when this was committed.

**Why.** Ask mode got none of six Qwen app replies right ([study 1200](../reports/study1200.md)). In practice runs it knows Qwen in familiar settings (95% with three replies, [978](../reports/study978.md)) but not in new ones (33%, [980](../reports/study980.md)). [The plan](goal1106.md) says what is missing is settings, not lists.

**Why this source is allowed.** [Qwen4 35B](https://huggingface.co/Qwen/Qwen4-35B-A3B) is one of our 32 targets, and Qwen gives its files away under the Apache 2.0 licence. We run it ourselves, so the Qwen app's terms, which forbid bots and restrict learning, do not come into it. The 4-bit copy used here ([Unsloth](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)) has the same licence. Cost: $0, on Kaggle's free GPUs.

## Collection

`mira/ask/kaggle1207.py`, unchanged from this commit, in a private Kaggle notebook with GPU T4 x2. It sends the page's question once per job and trains nothing.

| Use | Settings (instructions given before the question) | Thinking | Replies each | Replies |
|---|---|---|---|---|
| **learn** | 12 | off and on | 2 | 48 |
| **test** | 6 others | off and on | 3 | 36, in 12 groups of three |

The script fixes each reply's use before it exists. No setting is in both. If the script has to be repaired to run at all, the repair is noted here before anything is scored. Raw replies stay private.

## Which replies count

165 to 400 whole numbers and a normal finish. Anything else does not count, is not replaced, and is reported. A test group needs all three of its replies. If fewer than 9 of the 12 groups are complete, the result is "not completed".

## Scoring

Right is `qwen4-35b-a3b`, or a short list that contains it.

**Step 1. The live rules**, unchanged (model file sha256 starting `fda2f7ad7927df7d`), once on every complete test group. If 90% or more are right, teaching is not needed. The study stops there and says so.

**Step 2. The taught rules.** Only if step 1 is under 90%. The learning lists are added to the training table by the rule of [study 982](../reports/study982.md), as `enroll985.py` does it, with each setting and thinking level as its own app. Then the same test groups are scored once more. The cut-offs stay as they are.

| Test groups after teaching | Result |
|---|---|
| 75% or more right, at least 20 points above step 1, no more wrong names than before, and the harm check passed | **Pass:** propose the taught rules for the page |
| Under 60% right, or less than 5 points above step 1 | **Fail:** do not use them |
| Anything else | **Unclear:** do not change the page |

**Harm check.** In the practice runs of study 1100 (`taught1100.py`), no other company may lose more than 1 point of right answers with three replies, or gain more than 0.5 points of wrong names.

## Limits known now

- **This teaches Qwen4 35B only.** Whether it helps with Qwen4 Max or Qwen3.8 Max is unknown, and this study cannot show it.
- The 4-bit copy is slightly simplified. Its favourite numbers may differ from the full model's.
- Learning and test replies come from the same copy on the same computer. A pass means "works in new settings of this copy", not "works in the Qwen app". It does not count toward the mark of [study 981](study981.md).
- Step 2 needs the full training table. Most of it can be rebuilt from public lists, but the Kimi lists added by hand are with the owner, so the final version for the page has to be built there.

## Repairs

- **31 December 2026, before any reply existed.** The first Kaggle run stopped while building llama.cpp, because the build could not find NVIDIA's driver library. The model was never downloaded and no question was asked. The script now finds that library itself, and otherwise uses llama.cpp's own option that does not need it. The question, settings, uses, seeds and pass marks are unchanged.
