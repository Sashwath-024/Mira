# 992 • a larger reader

Locked 24 December 2026, before fitting. Local computation, $0. Only a 120-step speed test came first.

**Why.** Study 991 found Kimi K3 in 12% of essays. A simple test can tell Kimi from Claude with a score near 0.77, so there is a difference the reader misses. Two causes are plausible. The reader is small. And its company loss inherits weights balanced by version, so companies with many listed versions, such as Claude, count for more than Kimi or Qwen.

**Fit.** ModernBERT-large (Apache 2.0, revision `45bb4654`, safetensors SHA-256 `44510fec…`), 28 layers with the lowest 14 fixed, two epochs. It reads the 991 training rows, a larger earlier sample (45,000 rows instead of 30,000), and no rows from two uploaders that share answers with the 991 final. The company loss gets its own weights, equal in total for each company. Both changes are made together, so a gain cannot be credited to one of them. The hashed networks stay those of 991.

**Development data.** The 991 sources, plus the 991 final, now exposed. Only its prompt groups with no answer in any training row are used. Kimi rows of `prvsiyan` are left out of every choice, because that label failed its own check in 991.

**Choice.** Version: the 991 mix, or the 992 encoder at weight 0.5, 0.65 or 0.8, or the average of both encoders at 0.8, by mean accuracy over the 991 choice sources and the exposed final. WildClawBench is left out, since the networks saw its tasks. Company: the 991 choice, the 992 encoder, the 991 network with the 992 encoder, or all three averaged, by recall averaged over companies, then over sources, with coding and everyday counted equally. At most 2 points may be lost on SpeechMap and BullshitBench. The filter is refitted as in 991 with the exposed final added.

**Bar for a new final.** A sealed test is opened only if the chosen system finds at least 5 points more companies on the everyday score than 991, or 5 points more versions on average, with no more wrong names on outsiders in `CONFIRM4` and SpeechMap new makers than 991. Otherwise this ends as a development result.

**Also reported.** Kimi against Claude, Kimi and Qwen recall by source, all three answers, and outsiders.

**Limits known now.** Everyday development is still short essays. DeepSeek has no everyday development source here besides SpeechMap and BullshitBench.

## Added at 3:30, before training finished or any 992 score existed

Two sealed sets were downloaded. Only columns, label counts and answer lengths were looked at.

1. **Essay final.** `validation_vault_2700.csv` from `jamesweatherhead/name-that-llm-18-model-verified-corpus` v2 (Kaggle, CC BY-NC-SA 4.0, SHA-256 `9b18c228…`): 150 prompts, each answered by 18 models. The author asks that it never be used for training or tuning. Opened only if the bar above is met. Texts found in the pool, and prompt groups with an answer in training, are left out.
2. **App final.** `responses.csv` from `alinik/movie-questions-seven-ai-assistants` (Hugging Face, revision `21b3ae13`, SHA-256 `c66ed243…`): 271 film questions put to the free ChatGPT, Claude, Gemini, DeepSeek, Grok, Perplexity and Google AI Mode apps between 28 November and 17 December 2026. The answers are subject to each app's terms, so they are used for testing only, never for training, calibration or choices, and are not redistributed. It is opened once after the choice is committed, whether or not the bar is met, because MIRA has had almost no test on real apps. 970, 991 and the 992 choice are scored side by side.

For the apps, company counts for ChatGPT, Claude, Gemini and DeepSeek. The page showed `Sonnet 5.5` for Claude and `4 Hydrogen` for Gemini, so the version counts there too. Grok and Perplexity are outsiders, although Perplexity may run other companies' models. Google AI Mode is reported on its own. Refusals are left out. Intervals are over questions. All questions are about film and all answers could use web search, so this is a narrow slice of app use.
