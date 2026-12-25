# 991 • everyday paragraphs from an open pool

Locked 24 December 2026, before fitting. Local computation, $0.

**Why.** Studies 970, 972 and 990 found little left to gain on coding text by changing the recipe. Everyday replies rest mostly on one publisher, SpeechMap. A public contest, Name That LLM, has led many people to publish short paragraphs from 18 known models, often several models on one prompt. Six are on the target list: GPT-6 Astra, Claude Opus 5, Sonnet 5 and Fable 5, Kimi K3 and Qwen 3.8 Max. Gemini 3, GPT-5, Claude 4 and GLM serve as outsiders. DeepSeek is absent.

**Training text.** Name That LLM Open Pool v23 (Kaggle `crtproduction/name-that-llm-open-pool`, file SHA-256 `f65e5f54…`). Every row carries CC0, CC BY 4.0 or CC BY-SA 4.0. The contest's own files are not used, and neither are rows flagged as close to its prompts. Qwen 3.8 Max teaches the version only where the served ID is `0902`. Undated rows teach the company only and `prime` rows are dropped. Releases held back for rejection tests (GPT-5.6 Terra, Claude Opus 4.8, Gemini 3.7 Flash) never enter training. At most 5,000 rows per target, 1,500 per other release and 1,200 per source and release.

**Held out for choices.** All rows of three sources with many models: `prvsiyan/prvsiyans-extended-name-that-llm-dataset`, `zeminglii/ntl-own-exact-route-generations` and `earthmaker/ntl-own-prompt-generations`. Training rows that share a prompt or text with them are dropped.

**Fit.** The 970 encoder continues for two epochs on the pool and a 30,000-row sample of its earlier data, with a version loss and a company loss that also uses unlisted releases. The 970 hashed version networks and the company network are refitted with the pool and the two sources added in 990.

**Choice.** Version: 970 mix, or the 991 mix at encoder weight 0.35, 0.5, 0.65 or 0.8, by mean accuracy over the 970 calibration sources plus the held-out pool sources. Company: 970 network, 991 network, encoder company head, sum over versions, or an average of two, by recall averaged over companies, then over the sources no model trained on. Coding sources and everyday sources count equally. A change may cost at most 2 points on SpeechMap and BullshitBench. The filter is refitted as in 970 with the held-out pool sources as extra calibration.

**Final test, read once after the choice is committed.** `alisheryusufov/name-that-llm-13k-api-responses-with-provenance` v1 (Kaggle, CC BY 4.0, SHA-256 `83416cf6…`): 13,141 answers to its own prompts with the returned model ID on each row. Rows through an unverified gateway are left out, as are texts found in the pool. Only column names and label counts were looked at. Intervals are over its prompt groups.

**Report.** Version and company for each model, the three answers, false names on unlisted releases, 970 beside 991, and coding sources to show any loss there.

**Limits known now.** The final covers six listed versions and three listed companies plus GLM, no DeepSeek, and Gemini only through unlisted releases. Its texts are short essays written to instructions, not chats. Pool labels are the publishers' word.
