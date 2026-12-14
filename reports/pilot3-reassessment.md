# Pilot 2 reconsidered | 14 December 2026

**Retire the 32-byte view as the sole length control.** It was a useful stress test of what remains when input size is fixed. It also removed most of the observable answer and favoured opening conventions. Response length is an admissible feature of an uncensored answer in a specified environment. A token ceiling, injected wrapper, forced schema or stop rule can make it specific to deployment. Report both length-inclusive and length-controlled performance.

The original [Pilot 2 observations and conclusions](pilot2.md) remain frozen. The new analysis reads the same private archive, verified against its original digest. This post hoc check uses fold-fitted character 3–5 grams capped at 6,000 features, logistic regression and leave-one-domain-out estimation. This cap and the cubic length model differ from the earlier uncapped vocabulary and linear length model. Compare rows in this analysis internally. [Complete numbers](pilot3-lengths.json) · [Implementation](../mira/pilot3/lengths.py)

## How much information was lost?

Hold the *examples* constant across each row. Keep individual completed responses with at least the specified normalized width. Normalize case, whitespace and non-ASCII as in Pilot 2. Change only the observed prefix. Entries are five-class accuracy, percent.

| Minimum available | Answers | 32 | 64 | 96 | 128 | 192 | Whole normalized answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 64 | 522 | 22.2 | 24.1 | — | — | — | 29.5 |
| 128 | 426 | 26.3 | 26.1 | 26.8 | 28.2 | — | 31.9 |
| 192 | 304 | 30.9 | 27.6 | 30.9 | 30.6 | 31.6 | 36.2 |

Within all three cohorts the complete response did better than 32 bytes. The change was not monotone. The 32-byte score alone varied from 22.2% to 30.9% as eligibility changed. This is evidence of sensitivity to both input loss and sample selection. Unlike the original strict panel, these subsets need not be balanced across models. Even constant-width classifiers can exploit unequal training priors. On the 304-row panel a constant length control scored 28.6%. Do not assume a uniform chance baseline on filtered rows.

## Natural length and adjustment

Each held domain uses only its own strata to estimate evaluation overlap. Within domain × multiplicative 1.25-wide character-count bins, weight each model's answers by the smallest class count divided by that class count. Drop bins missing any model. Weights are for retrospective matching, never classifier inputs. Every training stratum is separate from held strata. Domain mix is controlled, but the method cannot guarantee identical tasks within a bin. The adjusted model subtracts the training least-squares feature expectation under an intercept and cubic log length from TF-IDF vectors before classification. Under weighting, class fitting is weighted but the projection and IDF are unweighted within the overlap set. This controls a specified trend only.

| Population | N | Length | Character | Adjusted character |
|---|---:|---:|---:|---:|
| All eligible EOS responses | 629 | 32.0% | 30.8% | 31.8% |
| Complete blocks | 580 | 33.1% | 28.1% | 29.7% |
| Complete, normalized | 580 | 33.6% | 29.5% | 29.8% |
| Natural length overlap | 183 | 21.0% | 25.8% | 23.3% |

Natural matching retained 31.6% of complete rows, weight sum 100, with weighted average lengths of 261–268 characters by class. The weight sum is not an independent sample count. Matched results apply to a narrow common-support population. Length appears useful in routine full-response attribution. Its portability to other templates and budgets is unverified.

## Why the previous gate was too brittle

The first pilot used eight calls per parent. Pilot 2 required twenty. Even with independent 99% individual completion, the chance of twenty complete calls is only 81.8%. At the observed 629/640 rate, an independence illustration gives about 70.7%. Actual failures cluster by task, so neither number is a predictive model. A 95% block gate implicitly demands about 99.74% per-call completion under independence. It measures engineering completeness, not statistical validity.

The three incomplete tasks removed 49 usable answers along with 11 failures. The original strict restriction removed three additional parents. All six exclusions were in the distractor arm. Character accuracy changed by 2.7 points between all eligible and complete responses in the new analysis. A changed estimate demonstrates selection sensitivity. Its direction relative to the missing counterfactual answers cannot be established.

Pilot 3 therefore preserves every attempted call and episode, uses matched pairs as the local comparison unit, and reports completeness by source and intervention. No capped answer becomes evidence. Complete-case sensitivity is mandatory. Operational flags trigger review rather than a result-dependent redefinition of the sample. Use a separate unclipped writing panel in future studies because short-answer diagnostics answer a different question.
