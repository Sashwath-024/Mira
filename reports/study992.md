# Study 992 • larger reader and first test on real apps

24 December 2026. Local computation, $0. [Plan](../research/study992.md), locked before fitting. The choice was committed before the app test was opened.

**Result.** The larger reader does not clear its bar and is not adopted. 991 stays the research candidate. On answers copied from real chat apps, every MIRA version is poor: 991 has the right company for 322 of 1,078, about 30%.

## Development

The locked rule chose both encoders averaged for the version and all three company models averaged. These sources also set the filter, so they are not independent.

| | 991 | 992 choice |
|---|---|---|
| Version, mean over sources | 58.8% | 60.3% |
| Everyday company recall | 62.9% | 65.0% |
| Coding company recall | 44.1% | 42.1% |
| Kimi in exposed essays | 12% | 14% |
| Outsiders given a wrong name, of 2,258 | 609 | 841 |

The bar asked for 5 points and no extra wrong names. It was missed on both counts, so the essay vault stays sealed. The larger reader and the new loss weights were tested together. Neither fixes Kimi.

## App answers, scored once

271 film questions put by another researcher to the free apps between 28 November and 17 December 2026. Right company by best guess, with 95% intervals over questions:

| | Replies | 970 | 991 | 992 |
|---|---|---|---|---|
| ChatGPT | 270 | 72 | 127 (41% to 53%) | 120 |
| Claude, page showed Sonnet 5.5 | 270 | 54 | 21 (5% to 11%) | 20 |
| Gemini, page showed 4 Hydrogen | 263 | 114 | 125 (41% to 53%) | 107 |
| DeepSeek | 269 | 48 | 47 (13% to 22%) | 64 |
| Page showed another or no version | 6 | 3 | 2 | 1 |
| **All four** | **1,078** | **291** | **322** | **312** |

What the filter lets through on those 1,078:

| | 970 | 991 | 992 |
|---|---|---|---|
| Right company only | 52 | 124 | 157 |
| Wrong company | 50 | 141 | 218 |
| A version, never right | 52 | 19 | 6 |
| Unknown | 924 | 794 | 697 |

- Where the page showed a listed version, the best guess had it in 12, 6 and 5 of 533.
- Claude is called GPT in 229 of 270 by both 991 and 992. 970 finds more Claude than 991, so 991 is worse there.
- Grok and Perplexity get a wrong name in 125, 154 and 174 of 539. Nearly all are Perplexity, which may run other companies' models.
- Google AI Mode, reported alone: Gemini in 144, 85 and 64 of 271.

## A possible cause

Counted after scoring. App answers have several paragraphs and almost no visible formatting marks: bold marks in 0% to 3%, headings and bullets in 0% to 2%. In SpeechMap 59% to 81% of replies have bold marks. The 991 passages have no marks but also no line breaks. So long, plain, multi-paragraph text was hardly in training, and it is what a person gets when copying from an app.

This is an explanation, not a tested result. The topic, web search and the apps' own instructions also differ. The app answers may not be used for training or choices, so the idea must be tested on other replies with their marks removed.

## Decision

992 is not adopted. No change to the installed app. The film answers are now exposed. Next: [study 993](../research/study993.md) measures what is lost when formatting marks are removed.

**Added later the same morning.** That was measured. Without marks, 991 falls from 9,014 to 8,851 right companies and from 7,212 to 6,676 right versions on 9,799 SpeechMap replies. So missing marks explain only a small part of the poor app result, and the main cause is still open.

**Limits.** One topic, one researcher's collection, web search available. ChatGPT and DeepSeek versions were not shown. Labels are the names of the apps.

Scores are in [tiers992.json](tiers992.json).
