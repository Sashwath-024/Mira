# Why MIRA is stuck, and what to do (24 December 2026)

## What fails, with our evidence

| Way of asking | Setting | Right version | Right company |
|---|---|---|---|
| Ordinary text | Publisher seen in training (SpeechMap, 991) | 74% | 92% |
| Ordinary text | New publisher, essays (991) | 29% | 45% |
| Ordinary text | New coding benchmark (970, no filter) | 16% | not comparable |
| Ordinary text | Real chat apps (991 and 992) | 5 or 6 of 533 | about 30% |
| 300 numbers | Setting seen, three replies (982) | 93% with short lists | |
| 300 numbers | Hidden route, three replies (980) | 76% with short lists | |

**Causes with evidence**

1. *A new setting changes the writing more than the version does.* Both ways of asking fall when the source is new, and ordinary text falls much further.
2. *Kimi, Qwen and DeepSeek write like Claude and GPT.* Our mix-ups go that way. Two outside groups found the same without us: ATLAS puts 85% of Kimi K2.6 texts with Claude and 91% of DeepSeek V4 Pro texts with GPT ([paper](https://arxiv.org/abs/2610.19583)), and Epoch AI finds Kimi K3 closest to Claude Fable 5 among 131 models ([article](https://epoch.ai/publications/evidence-of-distillation)).
3. *More of the same data does not help.* 965 to 972, 990, 992 and 993 changed the recipe or added text, and only 991, with new kinds of text, moved a new publisher clearly.
4. *Names given to outsiders.* Every gain in 991 to 993 let more outsiders through.

**Guesses, not shown yet**

- Which part of the app gap comes from the app's own instructions, web search or topic. Lost formatting is a small part (993).
- That thinking on is what makes Kimi K3.1 Pro chats unknown in Ask mode.

## How much ordinary text can give

- *Exact version from one ordinary reply:* no evidence, ours or published, that it works outside the training sources.
- *Company from one ordinary reply:* partly. The best published result we found for new topics and new versions together is 74%, with five companies, none of them Kimi, Qwen or DeepSeek, texts of 90 to 220 words and four large GPUs. Its topics-only result is 98%.
- *Exact version by asking a question:* yes, already, in known settings.

So the goal is reachable by asking. From ordinary text, aim for the company, and allow "Claude or Kimi" and "GPT or DeepSeek" as answers.

## What others do that we do not

| Practice | Source | Fits our limits | Decision |
|---|---|---|---|
| Learn from many app instructions and settings, tested on unseen ones | LLMmap, 60 system prompts | Needs replies from real apps | First: collect eight lists per model from real apps |
| One small language model per company, answer is whichever predicts the text best | ATLAS; Epoch uses 3 to 11 million parameters | Yes in Epoch's size on the laptop. ATLAS code has no licence, so write our own | Laptop: try next |
| Compare against a neutral model, reject when no company beats it | ATLAS section 6 | Yes, comes with the above | Laptop: use as the new filter |
| Split long text into parts and average | MultiGhostBench | Yes | Laptop: cheap check |
| Simple word-pattern counts beat neural readers on unseen authors | MultiGhostBench | Yes, already in the mix | Keep |
| Obscure-fact quiz | KBF | Partly | Checked in 983, not built |
| One-word answers, about 100 fresh chats | One Token Is Enough | Too many chats to paste by hand | No |
| Freeze cut-offs, test on untouched data once | Token Counts Are Not Model Lineage | Yes | Already done, 981 is locked |

## Ranked fixes

1. Real-app lists for Ask mode: eight per model, four at least. Largest measured gain (982).
2. Fair test of the live page on new chats (981).
3. A small language model per company for ordinary text, with a neutral model as the filter.
4. Pair answers for companies that write alike.
5. Up to five replies in Ask mode. Done.
