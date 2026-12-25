# Study 988: does learning from several places help in a new one?

Locked 24 December 2026, before any scoring here. Cloud only, $0.

**Question.** With the same amount of text, does training on two publishers name the company better on a third than training on one?

**Places.** All in English, with the model named per reply.

- [BullshitBench](https://github.com/petergpt/bullshit-benchmark) (MIT), answers to trick questions.
- [DeseretBench](https://github.com/DeseretBenchDev/DeseretBench) (CC BY-NC-SA 4.0), open answers. An earlier plan kept it for scoring only. Here it is also fitted for this one comparison, which the licence allows. No weights are kept.
- [LLM Econ Beliefs](https://github.com/PolicyEngine/llm-econ-beliefs) (MIT), new to MIRA. Only the short written reason in each answer is used. Reasons are about 370 characters, so four from one model are joined into one text.

**Design.** Claude, Gemini, DeepSeek, Kimi and Qwen, since DeseretBench has no GPT. For each left-out place: train on each of the other two alone, then on half of each. Same characters per company every time, versions in turn, five random draws. A second run on DeseretBench includes GPT in training. Study 987's cleaning (names masked, quotes straight, formatting marks removed) and its usual classifier.

**Reported.** Company right averaged over companies, per left-out place: each single place, their average, the better one, and the mix. "Several places help" needs the mix to beat the average of the two single places in all three, and the better single place in at least two. Also each company's share of curly apostrophes per source, counted before cleaning.

**Limits known now.** Three places, different kinds of text, few versions of Kimi, Qwen and DeepSeek, and small training sets. BullshitBench and DeseretBench were already scored in 987.
