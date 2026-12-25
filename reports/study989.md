# Study 989: quote marks, and extra Kimi replies from one place

24 December 2026. $0. [Plan](../research/study989.md) locked before scoring; numbers in `score989.json`. Quick classifier, formatting marks removed, about 330 to 810 BullshitBench training replies per company.

## A. Quote marks

| Trained on | Scored on | New publisher: average | Claude | Same publisher: average | Claude |
|---|---|---|---|---|---|
| Quotes as published | as published | **40%** | 94% | **70%** | 91% |
| Quotes as published | all made curly | 24% | **13%** | 56% | **20%** |
| Quotes as published | all made straight | 37% | 94% | 62% | 91% |
| All straight | all made straight | 37% | 91% | 69% | 89% |

- **By the locked rule, straight quotes are not better.** On the new publisher they cost 3.5 points (95% range 1.5 to 5.5) and at home 1 point (0.3 to 1.8). Most of the loss is Qwen, 39% to 24%: every Qwen reply there with an apostrophe has curly ones, which helps by luck of that publisher.
- **They do remove a large weakness.** If an app turns quotes curly, the as-published model loses nearly all of Claude. The straight model can't be moved that way. For pasted app replies that matters more than 3.5 points on API text.
- When every quote is straight anyway, the two models tie on the new publisher (37% each), and the straight one is ahead at home, 69% to 62%.
- Other companies' replies called Kimi hardly change with straight training: 5.6% to 6.1% on the new publisher and 7.1% to 8.6% at home.

## B. Extra Kimi replies from one other place

Share of other companies' replies called Kimi (Kimi itself right in brackets), by the extra rows' share of Kimi's weight:

| Added from, scored on | 0% | 5% | Natural | 50% | 90% | Every company added |
|---|---|---|---|---|---|---|
| Econ Beliefs, DeseretBench | 8% (23%) | 11% (28%) | 9% (25%) | 7% (18%) | 0% (1%) | 14% (26%) |
| DeseretBench, BullshitBench | 9% (58%) | 9% (59%) | 9% (57%) | 6% (50%) | 1% (15%) | 9% (61%) |
| DeseretBench, Econ Beliefs | 22% (62%) | 28% (69%) | 28% (69%) | 20% (57%) | 1% (4%) | 29% (67%) |

Natural share was 28% for Econ Beliefs and 13% for DeseretBench.

- **No consistent lean, by the locked rule.** Only one of three tests rose by 3 points or more (6 points, range 5 to 8).
- **More weight did the opposite.** With 50% or 90% on the extra place, fewer replies were called Kimi and Kimi itself was missed. The classifier then learns the extra place's look instead of Kimi's.
- **Limiting to 5% did not help**, and neither did adding every company from the same place: the rise was as large or larger in two of three tests.
- There was no steady lean to remove, so whether weighting fixes one was not really tested.

## Limits

This is a word-pattern classifier with small sets, not the laptop's text encoder and its own chat collections. It doesn't clear those collections. DeseretBench has one Kimi version and no GPT, and has been scored many times. Econ Beliefs is scored near guessing for several companies.
