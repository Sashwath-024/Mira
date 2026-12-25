# 990 • separating the writer from the coding app

24 December 2026. $0 spent, one laptop. [Plan](../research/study990.md), locked before fitting. **None of the ideas helped. The final source was not opened.**

15 candidates were compared by leaving out one source at a time. The score is the share of replies whose company is right, averaged over companies, then over 11 sources.

| | Score | GPT, Claude, Gemini | Kimi, Qwen, DeepSeek |
|---|---|---|---|
| `old`, the 970 recipe | 43.6% | 66.6% | 21.6% |
| `more`, two new sources | 44.0% | 64.1% | 25.3% |
| `offset`, learned offsets for source and company | 44.0% | 64.7% | 24.9% |
| `release`, names every release | 43.7% | 61.0% | 28.0% |
| `release offset` | 43.7% | 62.5% | 26.3% |
| `old + release`, highest under the rule | 44.4% | 65.6% | 24.8% |

The rule picks `old + release`, but its lead of 0.8 points is too small to matter, and the candidates that find more of the last three companies lose about as much on the first three. Training on one more setting did not carry over to others: DeepSeek is found in 2% to 6% of Roller replies and Qwen in none of the Android ones, whatever the recipe.

**Change to the plan.** The plan would have scored the winner on OpenRSI. That test was cancelled before any reply from it was collected, so it stays sealed for a method with a clear gain. 970 stays the candidate.

**What it means.** The way the network is trained is not what holds it back. The hashed word features seem to have little left to give on new coding text. The next study changes the text reader and the training text instead.

New training replies: 1,218 from Agentic Robotics Coding Traces (CC BY 4.0) and 1,550 from Roller (MIT), counted in [collect990-train.json](collect990-train.json). All scores are in [net990.json](net990.json).
