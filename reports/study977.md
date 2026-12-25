# Study 977: more lists and more measurements per list

Candidate built from the 975 rules. It was on the browser page until [978](study978.md). It has no locked test of its own, because every free list found so far is used up.

## What changed

- 1,302 more lists for training: everything 975 and 976 had reserved.
- 318 more measurements per list: the opening numbers, signed steps, every second number, how soon a number repeats, near-repeats, and the favourites of each half.
- New cut-offs with the same aims. Nothing else in the rules changed.

Tried and dropped: treating heavy thinking as separate models, other shrinkage values, separate cut-offs per company, longer patterns, tens and last digits together.

## Practice results

Cross-validated with prompt settings and unlisted models held out, every model weighted equally, in percent. Both rows are tuned the same way on the same lists. The measurements were picked by these numbers, so the second row is a little flattering.

| Replies | Measurements | Exact right | Right version or short list | Wrong | Unknown |
|---|---|---|---|---|---|
| 1 | 975 | 53.8 | 71.0 | 2.1 | 17.4 |
| 1 | 977 | 60.0 | 77.0 | 1.8 | 14.9 |
| 3 | 975 | 67.3 | 86.7 | 0.3 | 7.5 |
| 3 | 977 | 73.5 | 90.4 | 0.4 | 5.5 |

With three replies, unlisted models get a listed name in 1.4% (older versions) and 2.4% (other companies) of cases.

Kimi is far behind. In a stricter run with cut-offs also chosen on other lists, 39% of three-reply Kimi groups got the right version or short list and 52% came out as unknown. Every other company was above 80%.

## Eight lists from real chats

These took no part in training or in choosing anything, though 974 and 975 had been scored on them before.

| Chat | 975 | 977 |
|---|---|---|
| Gemini Helium | short list of two | exact |
| GPT-6.3 Astra, first | short list of three | exact |
| GPT-6.3 Astra, second | unknown | unknown |
| GPT-6.3 Astra, third | short list of two | company |
| GPT-6.3 Astra, all three | company | exact |
| Claude Opus 5.6 | exact | exact |
| DeepSeek 4.1 Flash | 1214 update | 1214 update |
| Kimi K3.1 Pro | unknown | unknown |
| Kimi K3 | unknown | unknown |

The DeepSeek app may well serve the 1214 update, so that answer can be right. Eight chats are too few for a rate.

## Next

Kimi lists from real chats, some to learn from and some to test. Then one locked test of 977 on chats nobody has scored.
