# Study 1204: has Ask mode met its "good enough to rely on" mark? 28 December 2026

This adds up tests that were already scored. No new replies, no new scores, $0.

**Answer: yes as the rule is written, but only just, and it depends on counting ChatGPT's Work mode.** Without Work mode the mark is not met. The success is with GPT, Claude and Gemini. Kimi and Qwen still fail.

## The mark

[Study 981](../research/study981.md) set it on 23 December, before any of these chats existed.

| | Needed | Found |
|---|---|---|
| Replies from real chat apps, model name shown | 20 | **33** |
| Listed models | 6 | **11** |
| Right version or short list, one reply at a time | two thirds (22 of 33) | **24 of 33 (73%)** |
| Wrong names | at most 1 in 10 | **0** |

Of the 33: 21 exact (three of them the shared name for GPT-6.1 Sol), 3 right short lists, 1 company only, 8 unknown.

## By company

| Company | Right, one reply | Three together | From |
|---|---|---|---|
| GPT | 12 of 12 | 4 of 4 | GPT-6 Luna, 6.1 Sol, 6.2 Sol, 6.2 Astra |
| Claude | 8 of 9 | 3 of 3 | Haiku 5.5, Opus 5.6, Sonnet 5.6 |
| Gemini | 3 of 3 | 1 of 1 | Helium |
| Kimi | 1 of 3 | 0 of 1 | K3.1 Pro |
| Qwen | 0 of 6 | not scored | Qwen4 Max, Qwen3.8 Max |

Three replies together: 8 of 9 groups right (7 exact, and the shared name for GPT-6.1 Sol), none wrong. The two Qwen groups were never completed, so they were not scored together.

## Which replies count

The mark was set first, but **how to read it for these cases was decided after the scores were known**. So every other reading is shown too.

| Reading | Right | Mark met? |
|---|---|---|
| **Main count** | **24 of 33 (73%)** | **yes** |
| Add Gemini Hydrogen in Antigravity | 27 of 36 (75%) | yes |
| Add the Astra chat that showed two answers | 26 of 35 (74%) | yes |
| Add the two Kimi replies scored before the page changed (one wrong name) | 24 of 35 (69%) | yes |
| Leave out GPT-6.1 Sol, which was not planned | 21 of 30 (70%) | yes |
| Leave out Qwen replies that were far too long | 24 of 29 (83%) | yes |
| **Leave out ChatGPT's Work mode** | **15 of 24 (63%)** | **no** |

- **Work mode counts** because it is inside the ChatGPT app and shows the model's name. Study 1106 counted the Gemini app's Task mode in the same way.
- **Antigravity does not count.** It is a coding tool, and [study 986](../research/study986.md) kept Claude Code replies out of this mark for that reason.
- **The long Qwen replies count,** as misses. 981 drops only lists that are too short.
- **The two-answer Astra chat does not count,** because the app does not say whether both answers came from the chosen model.
- **The two older Kimi replies** used earlier rules, and 981 says to report them apart.
- Replies from apps that showed no model name (DeepSeek, and some ChatGPT chats in 1106) never qualified.

## What this does not show

- **That MIRA works on every model.** Eleven of 32 targets are here, and most have three replies from one app. Fable, Neon, Argon, Carbon, DeepSeek versions and GPT-6.3 Astra are not in the count.
- **A firm rate.** Replies from one model are alike, so 33 replies are closer to 11 separate checks. Testing more Kimi and Qwen would pull the rate down, and more GPT and Claude would push it up.
- **Names were taken from the app,** as reported by the person who did the chats.

## What to do with it

1. The page could say: tested in real chats on some GPT, Claude and Gemini models, use three replies, and expect "unknown" for Kimi and Qwen. The page has not been changed.
2. The most useful new test is ordinary Chat, or models not yet tested, because the result leans on Work mode.
3. Kimi and Qwen need better examples or a better question, not more tests of the same kind.

## Sources

[Study 1106](study1106.md) (18 replies) and [study 1100](study1100.md) are on `main`. The others were in open pull requests when this was written: [1200, Qwen](https://github.com/Sashwath-024/Mira/pull/4) (6), [1202, Hydrogen](https://github.com/Sashwath-024/Mira/pull/5) (3, not in the main count) and [1203, GPT](https://github.com/Sashwath-024/Mira/pull/6) (9 that count, 2 shown).
