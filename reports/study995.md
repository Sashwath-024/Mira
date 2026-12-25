# Study 995 • text without typing marks

24 December 2026. Local computation, $0. [Plan](../research/study995.md); its pass conditions were set before the form was chosen.

**Result.** Not adopted. Straightening quote marks makes MIRA steady when a page changes them, but this version failed two of four conditions. The LinkedIn final stays sealed.

## The cause

Training Claude replies almost never have curly apostrophes, and GPT replies usually do. Real apps differ: 97% of the Claude app answers have them and 13% of the ChatGPT ones. Changing only the quote marks, the 991 encoder alone gives the right company for:

| Text | As it is | Straight | Curly |
|---|---|---|---|
| 270 Claude app answers | 17 | 266 | 17 |
| 270 ChatGPT app answers | 150 | 125 | 220 |
| 263 Gemini app answers | 183 | 180 | 178 |
| 269 DeepSeek app answers | 85 | 46 | 93 |
| 899 Claude replies, SpeechMap | 844 | 844 | 399 |

Quote marks explain most of the Claude app failure. They do not explain the DeepSeek or Gemini mistakes.

## The conditions

| Against 991 | 991 | 995 | Needed | Met |
|---|---|---|---|---|
| Held sets, worst of three readings | 43.8% | 53.1% | at least +5 points | yes |
| Held sets, text as it is | 55.6% | 53.1% | at most −2 points | no (−2.6) |
| SpeechMap company | 92.0% | 92.1% | at most −5 points | yes |
| Outsiders given a wrong name | 609 | 763 | at most +10% | no (+25%) |

The first two rows are company recall, averaged over companies and then over eight sets.

995 also carries the chats, company weights and encoder of 993 and 994. Study 994 has those without straightening and gave 775 wrong names, so they are the likely source of the extra ones. [Study 996](../research/study996.md) tests this.

## The film answers, exposed check only

These answers led to the idea, so they cannot confirm it. Right company as best guess:

| App | Answers | 991 | 995 |
|---|---|---|---|
| Claude (Sonnet 5.5) | 270 | 21 | 243 |
| ChatGPT | 270 | 127 | 76 |
| Gemini | 263 | 125 | 99 |
| Google AI Mode | 271 | 85 | 63 |
| DeepSeek | 269 | 47 | 57 |

Claude is repaired. The others now lean to Kimi: 153 Gemini, 133 DeepSeek and 216 of 268 Grok answers are called Kimi. The exact version is still almost never right.

Scores are in [tiers995.json](tiers995.json) and [form995.json](form995.json).
