# Study 993 • replies with the formatting marks removed

24 December 2026. Local computation, $0. [Plan](../research/study993.md), locked before scoring. No new sealed test was opened.

**Result.** Not adopted. Training on text with and without marks makes the best guess better almost everywhere, but it missed the locked bar: 4.95 points on the version where 5 were needed, and more wrong names on outsiders. 991 stays the research candidate.

**What missing marks cost.** Without bold marks, headings and bullets, 991 falls on 9,799 SpeechMap replies from 7,212 to 6,676 right versions and from 9,014 to 8,851 right companies. This is a small part of the poor app result in [study 992](study992.md).

| Best guess, or wrong names | 991 | 993 |
|---|---|---|
| SpeechMap plain, right version of 9,799 | 6,676 | 7,161 |
| SpeechMap plain, right company | 8,851 | 9,050 |
| SpeechMap as is, right version | 7,212 | 7,432 |
| SpeechMap as is, right company | 9,014 | 9,126 |
| New makers given a name, of 1,326 | 329 | 426 |
| New makers, plain, given a name | 306 | 402 |
| `CONFIRM4` outsiders given a name, of 932 | 280 | 301 |

The chosen 993 system was the encoder at weight 0.8 for the version and the average of network and encoder for the company. The version cut fell from 0.92 to 0.52 once plain SpeechMap and BullshitBench replies joined the filter's calibration, so the filter lets more through. Those replies come from publishers in training, where the classifier is most often right. That is a likely cause of the extra wrong names, not a tested one.

SpeechMap taught both models on other questions, so these gains show a repair on a known publisher only. The film answers were not scored again, since 993 is not adopted.

## Ordinary chats, first look

Step 1 of [study 994](../research/study994.md). Open chat answers by one writer per publisher, none of them in training:

| Publisher | Writer | Replies | Right company, 991 | 993 |
|---|---|---|---|---|
| `jcudit` | Kimi K3 | 2,559 | 692 (27%) | 782 |
| `pyrod3v` | Kimi K3 | 736 | 82 (11%) | 70 |
| `Jackrong` | Qwen 3.8 Max | 2,778 | 597 (21%) | 647 |
| `luvette` | DeepSeek V4.1 Flash | 631 | 52 (8%) | 65 |

Kimi is mostly called Claude. Qwen is mostly called GPT. DeepSeek is called GPT or Claude. This is the clearest gap found so far: MIRA knows these three from SpeechMap questions but not from ordinary chat. Study 994 trains on them. Labels are the publishers' word.

Scores are in [plain993.json](plain993.json), [tiers993.json](tiers993.json) and [chat994.json](chat994.json).
