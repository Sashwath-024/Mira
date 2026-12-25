# Study 987: one small language model per company, for ordinary replies

Locked 24 December 2026, after reading model names and counts and before any scoring. Cloud only, $0.

**Question.** Outside work (ATLAS, Epoch) names the company by asking which company's own language model predicts the text best. Does that carry over to a new publisher better than our usual classifier, trained on the same text?

**Training text.** [BullshitBench](https://github.com/petergpt/bullshit-benchmark) (MIT): all V1 questions and 50 of the 100 V2 questions, split by hash as in study 963. The next 15 V2 questions set the choices, and the last 35 are the same-publisher test. Six target companies, every version they have there. Gemma counts as Google, and open GPT models as OpenAI.

**New-publisher test.** Open answers in [DeseretBench](https://github.com/DeseretBenchDev/DeseretBench) (CC BY-NC-SA 4.0, evaluation only, nothing fitted on it): Claude, Gemini, DeepSeek V4.1 Flash, Kimi K3, Qwen3.8 Max. It has no GPT, so it only shows how often others are called GPT. Small models run at home that belong to a target company are left out. Models from other companies test the "unknown" side.

**Text cleaning, same for every method.** Company and model names masked, curly quotes made straight (the laptop thread found quote marks were a false clue). A second version also drops headings, bold, bullets and code marks.

**Methods.**

- A: usual classifier, character and word patterns with logistic regression, companies weighted equally.
- B: one count-based language model per company (characters, up to 7 back), trained on the same amount of text for each. Score is the average log chance per character minus a neutral model trained on all companies in the source.
- C: the same with words, up to 3 back.
- D: A, B and C mixed by a small regression fitted on the 15 choosing questions.

**Reported.** Company right, averaged over companies so that Claude's many versions don't dominate, on 35 questions and on the new publisher. Also the share of outside models kept when 90% of same-publisher known replies are kept. The best method is chosen on the 15 questions. A method is worth passing to the laptop only if it beats A on the new publisher by at least 5 points. Otherwise it is reported as no gain.

If count-based models look useful, a small neural one is the next step; if they don't, that doesn't rule the neural one out.
