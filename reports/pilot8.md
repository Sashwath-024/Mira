# MIRA 8 • Identifying models using same-question references

**Research preview only.** Eight answers were enough to rank the correct local configuration first in 311/320 known cases on the original assessment. That result came from a secondary comparison. In a fresh same-bank repeat with a changed instruction and temperature, the same verifier ranked 290/320 correctly. It also let **39/160 unfamiliar cases** through its similarity screen. Neither trial validates unrestricted identification, unseen families, passive text, proprietary models or reasoning effort.

[Desktop guide](../docs/pilot8.md) · [Design](../research/pilot8-protocol.md) · [All results](pilot8.json) · [Repeat design](../research/pilot8-repeat.md) · [Repeat results](pilot8-repeat.json) · [Audit](pilot8-quality.json)

## How the model works

We cached two independent answers from each candidate for each question. A logistic verifier learns which differences distinguish authors by comparing an anonymous reply with each candidate's pair. It measures agreement on characters, numbers, format, simple task requirements and lexical coding patterns. It estimates which similarities are generic by looking at agreement between candidates. No candidate ID goes into the verifier. Training uses only known development sources. The byte classifier learns source identities directly from UTF-8 patterns. Fusion equally weights both standardized score vectors.

The price of this design is access to the candidates. Each eight-question set requires 160 reference generations up front. Only the eight anonymous replies are needed once that bank is cached. Controls without a bank have a smaller enrollment cost. The bank includes the actual assessment questions by design, without their anonymous query draws. This answers a narrower question than attribution from arbitrary responses.

## Exact identification before abstaining

Each column uses the same 320 known episodes. Entries are correct counts. Budgets follow one common shuffled order.

| Method | 1 | 2 | 4 | 8 |
|---|---:|---:|---:|---:|
| Frozen Pilot 6 | 43 | 47 | 75 | 97 |
| Byte classifier | 67 | 71 | 96 | 96 |
| Reference cosine | 161 | 205 | 235 | 279 |
| Shape and compliance only | 122 | 149 | 189 | 244 |
| Single reference | 155 | 193 | 240 | 281 |
| Without explicit equality | 176 | 224 | 263 | 303 |
| Verifier | 186 | 234 | 272 | 311 |
| Fusion | 143 | 192 | 249 | 283 |
| Shifted verifier | 146 | 207 | 239 | 290 |
| Shifted fusion | 119 | 161 | 209 | 268 |

The registered primary comparison was fusion versus byte at eight questions. Fusion gained 187/320 (58.44 points, paired panel bootstrap 95% interval 53.44–63.13, exact two-sided panel sign-flip p = 4.66 × 10⁻¹⁰ under exchangeability). All 32 panel differences favored fusion. These intervals condition on fixed templates, sessions, sources and instructions. They do not measure uncertainty across new families. The byte control was weak and the contrast includes access to same-question references. No evidence of novelty follows.

Removing the byte contribution improved the exploratory result, especially on Coder7B (11/32 to 32/32). Matching without explicit equality also worked well, though cosine still encodes exact agreement. The two-draw comparison includes doubled reference cost. Original verifier family accuracy was 98.1% and shifted family accuracy 95.3%.

## What a user actually receives

The screen compares mean reference similarity against a frozen cutoff from 120 calibration cases for each budget. A repeated calibration score is retained at the boundary. Scores are uncalibrated rankings. The app shows the top three only if the screen accepts. All accuracy figures here measure first place.

| Eight replies | Original | Shifted |
|---|---:|---:|
| Verifier raw accuracy | 311/320 (97.2%) | 290/320 (90.6%) |
| Known cases accepted | 289/320 (90.3%) | 257/320 (80.3%) |
| Correct among accepted knowns | 280/289 (96.9%) | 240/257 (93.4%) |
| Correct accepts among all knowns | 87.5% | 75.0% |
| Unfamiliar accepted | 43/160 (26.9%) | 39/160 (24.4%) |
| TinyLlama, Danube, OLMo, Falcon, Smol135 accepted out of 32 each | 13, 3, 11, 13, 3 | 8, 5, 10, 14, 2 |

In the repeat the verifier beat fusion on 19 panels, tied on 12 and lost on one. Accepted-known accuracy also exceeded fusion (240 versus 214 correct of 257). This met the [desktop default rule](../research/pilot8-repeat.md). The repeat reused the locked library and all templates. The new prefix and temperature changed together. Even at eight questions, shifted Coder500 recall was 23/32, and the screen accepted only 8/32 known Smol360 cases. At one question 110/160 shifted unfamiliar cases passed. Always prefer eight replies. All five stress sources appeared previously. A new population may perform much worse.

## Evidence and limitations

The [engineering check](pilot8-factorial.json) used 960 disposable slots. All 15 configurations passed ≥61/64. Frozen empty vectors fell from 155/478 valid single-result answers to 8/477 three-result answers. This also changed the information requested. It does not isolate format effects.

The main study had 16 development, 12 calibration and 32 assessment panels. Each uses eight questions. The three partitions have distinct wording and blueprints with related operations, repeated within partition. The collector hashed 9,600 references before starting the 6,080 query calls. One interrupted reference session resumed from completed batches, yielding 96 processes. There were 15,605 usable of 15,680, with 75 length stops. Normalized known answers coincided within 596/1,440 question-draw groups. Five normalized strings crossed phases. All duplicates were kept. Fifteen answers matched the redaction mask. Invalid text was excluded from evidence. Empty episodes count as errors. The shifted run had 3,810 usable of 3,840.

Danube (238/256) and Smol135 (242/256) failed the 95% original completion gate. Danube failed again at 239/256. Stress acceptance also exceeded the 10% gate. **No production promotion.** Two independent fits generated identical model and decision hashes. A separate AI reviewer verified original counts, calibration and paired inference. AI assistance covered implementation and writing. ₹0 service expenditure, no hosted generation or sealed access. Earlier studies and quarantined public data remain separate.

Next priority is independent reference enrollment on a different day, unseen wrappers, entirely new templates and fresh unknown sources. Compare candidate-relative rejection with simple similarity on separate calibration data. Protect minimum coverage per known source. Challenge the classifier with edited responses and detect source switching before expanding to frontier systems with verified access.
