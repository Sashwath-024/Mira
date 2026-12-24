# 994 • everyday chats from Kimi, Qwen and DeepSeek

Locked 24 December 2026, before any of these replies was scored. Local computation, $0.

**Why.** 991 finds Kimi K3 in 12% and Qwen in 23% of held essays, and DeepSeek in about 17% of app answers. Its everyday training for these three rests on SpeechMap, BullshitBench and short essays. Ordinary chat answers from them are missing.

**Sources**, all from Hugging Face with pinned revisions and SHA-256 in `mira/unified/collect994.py`:

| Publisher | Writer | Replies kept | Licence |
|---|---|---|---|
| `jcudit/kimi-k3-general-chat-traces` | Kimi K3, prompts from OASST2 | 2,559 | Apache 2.0 |
| `pyrod3v/Kimi-K3-STEM-Reasoning-750` | Kimi K3, science questions | 736 | CC BY 4.0 |
| `Jackrong/Qwen3.8-2.4T-A95B-Distill` | Qwen 3.8 Max, no code | 2,778 | Apache 2.0 |
| `luvette/DeepSeek-V4.1-Flash-SFT` | DeepSeek V4.1 Flash, no coding rows | 631 | CC BY 4.0 |

Reasoning is dropped and only the answer is read. Qwen and DeepSeek replies carry no dated version, so they teach and test the company only. Labels are the publishers' word.

**Step 1, measure.** 991 and 993 give a company, and for Kimi a version, on all four. If the mean company accuracy over Kimi, Qwen and DeepSeek is 70% or more, the gap is elsewhere and no training follows.

**Step 2, train.** The 991 or 993 encoder, whichever is the candidate then, continues for one epoch, and the hashed networks are refitted, with `jcudit` and 70% of the prompts of `jackrong` and `luvette` added. `pyrod3v` and the other 30% are held out.

**The danger.** Each source has one writer. A model can learn that ordinary chat means Kimi or Qwen. So gains on these sources do not count alone: GPT, Claude and Gemini replies must not be lost.

**Final, sealed until the choice is committed.** `eloquend/chatgpt-claude-gemini-linkedin-posts` (CC BY 4.0): 12 rough notes turned into LinkedIn posts by GPT-6 Luna, GPT-6.2 Sol, Claude Sonnet 5.5, Claude Opus 5.5, Gemini 4 Neon and the unlisted Gemini 3.5 Flash-Lite, 216 replies through the makers' own services. Only columns and counts were looked at. Intervals are over the 12 notes, so they will be wide.

**Adoption.** Company accuracy on held `pyrod3v` rises at least 10 points, SpeechMap and the LinkedIn final each lose at most 2 points on the company, and outsiders in `CONFIRM4` and new makers get at most 10% more wrong names. Otherwise this ends as a development result.
