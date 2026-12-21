# MIRA Conversation Lab

[Open the separate Windows lab](../Start%20MIRA%20Conversation%20Lab.cmd) and paste a single nonprivate answer without speaker names, prompt or chat history. The lab runs locally on CPU, saves no user answers and makes no API calls. An inconclusive result means the score fell below a fixed threshold. A displayed family is only a resemblance among five candidates. Do not use it to establish provenance or make decisions about people.

## What improved

We compared the frozen Diversity word model with the corrected transfer model. Both could pick GPT, Claude, Gemini, Mistral or Llama. The new ShareChat test contains only three of those families as known answers. The numbers below measure correct first guesses before either system can abstain.

| Platform | Word | Transfer | Transfer accepted | Right among accepted |
|---|---:|---:|---:|---:|
| ChatGPT | 202/600 | 445/600 | 446/600 | 366/446 |
| Claude | 29/31 | 30/31 | 29/31 | 29/29 |
| Gemini | 14/100 | 83/100 | 85/100 | 74/85 |
| Pooled | 245/731 | 558/731 | 560/731 | 469/560 |

Equal weight per platform gives **47.1% to 84.6%**. The Claude increase was one reply. The corrected model got 76.3% right pooled, and at the lab cutoff returned a correct name on 469/731 attempts (64.2%). Counting only its answers gives 83.8% at 76.6% coverage. Always choosing ChatGPT would get 82.1% pooled because the sample is skewed, with 33.3% macro recall. The study targets equal family recall. Its sampling mix cannot estimate market-wide performance.

[Full tables](fresh-tables.md) · [Corrected fit](fresh-balanced.json) · [Initial fit](fresh.json) · [Data audit](fresh-audit.json) · [Selection grid](fresh-fit.json)

## What broke and why we changed it

The [first locked comparison](../research/fresh.md) chose centered character logits with weight 2 by development macro recall. ShareChat macro recall rose 45.0 percentage points to 92.1% (paired 95% interval for the gain 40.9 to 49.2 points, 10,000 stratified thread resamples). That interval conditions on this training run and assumes independence between threads. It applies only to the original primary comparison. The score fell to 56.9% when whitespace was collapsed and common Markdown characters removed. Double newlines appeared in about 71% of ChatGPT training replies, 6% of Claude and 1% of Gemini. Export conventions can provide shortcuts. Normalization also removes genuine style.

In a separate [exploratory study](../research/fresh-transfer.md), the stack learned from original and reformatted chats, AlpacaEval and MAABench development data. It uses word and character scores, a character model trained on normalized responses and formatting counts. An independent binary classifier combines uncertainty measures with evidence learned from four additional model families. The model uses no sender labels at prediction time.

The [first transfer run](fresh-transfer.json) weighted 16 domain–family cells equally, overrepresenting the five-family sources. The corrected fit gives each domain one quarter of the weight and equal weight within domain, with independent calibration. The overlap check retained all 240 background development replies. Both runs are retained. The corrected score was 81.7% on reformatted chats. All repeated tests are exploratory. No sealed test was used.

* Independent [Anthropic Interviewer](https://huggingface.co/datasets/Anthropic/AnthropicInterviewer) check, Handa et al. (2025), data CC BY. Forced Claude recall was 1,206/1,247 versus 1,133/1,247. The lab accepted 974 and correctly labeled 971. This is a scripted single-family role. We used the first eligible AI follow-up after two user turns, excluding explicit masked references, with line-based speaker parsing. Quoted speech may still confound the parser.
* Older [Talking to Chatbots](https://huggingface.co/datasets/reddgr/talking-to-chatbots-chats) ChatGPT recall was just 245/600 (previously 89). The 465-answer Mer replay reached 253/465 from 205, still below always guessing Claude. Five-family AlpacaEval fell from 60% to 54%. Tutoring macro recall fell from 48.0% to 40.2%, including only 57/884 Gemini answers correct. The original apps remain available.
* Grok false accepts fell from 491 to 456 of 600 at the respective saved cutoffs. At approximately 80% macro known coverage the change was 488 to 434. At matched coverage on AlpacaEval, ChatGLM2 went from 71 to 36 false accepts and Phi-2 from 57 to 39 per 100. The binary filter can hurt. On reformatted chats it accepted 481 Grok answers versus 468 for transfer confidence alone at matched coverage. On tutoring it accepted 831/884 Qwen answers at the saved cutoff. Abstention is unreliable.

## Scope and reproduction

[ShareChat](https://huggingface.co/datasets/anoynsharechat/sharechat/blob/main/README.md), April 2023 through October 2025, describes CC BY-NC 4.0 for structure and distribution. Treat underlying content rights separately. Private noncommercial analysis only. These are platform labels with unknown routing. There is no confirmed exact version, effort or current service coverage. We skipped gated collections. [Reddgr](https://huggingface.co/datasets/reddgr/talking-to-chatbots-chats) lists Apache 2.0. The initial local Parquet copy was replaced with masked projections. [AlpacaEval](https://github.com/tatsu-lab/alpaca_eval) adds Yi, Cohere, Falcon and DBRX as background, and ChatGLM2 and Phi-2 for testing. The two missing Phi-2 instructions were outside the test split. See [prior study](diverse.md) for inherited data and limitations.

Checksummed sources yielded 28,470 ChatGPT, 350 Claude, 1,463 Gemini and 3,173 Grok candidate threads before caps and overlap checks. Specialist fitting used 4,000 ChatGPT, 205 Claude and 798 Gemini threads. English labeling, filtering and first eligible turn selection change the population. Prefix and prompt checks cannot eliminate reposts, repeated users, translations, or every earlier prompt because some earlier keys encode IDs. Automated masking is imperfect. No chat text or fitted weights in Git. No purchases or hosted jobs. AI-assisted coding, analysis and independent review.

To replay from the project environment with existing private artifacts, run the following. The second command verifies all corrected scores from saved arrays. The original cell-weighted implementation is preserved at d81c59f.

```powershell
.\.venv\Scripts\python.exe -m mira.fresh.evaluate
.\.venv\Scripts\python.exe -m mira.fresh.transfer
.\.venv\Scripts\python.exe -m mira.fresh.tables
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

A fresh build also needs the original Diversity data and models. In an empty study directory use the fresh modules in order, intake with arguments chatgpt claude gemini grok reddgr, background, data, model, evaluate, interviews, then transfer at d81c59f to produce the normalized specialist. Return to the corrected code for transfer and tables.

**Next decision.** Prioritize independently labeled, consented Gemini and Claude answers to the same questions, with dates and preserved rendered and plain text. Hold out entire providers, collection pipelines and time windows. Require lower false acceptance at matched coverage on unseen sources before considering promotion.
