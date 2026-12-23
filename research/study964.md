# 964 • rejecting unlisted models

Locked 23 December 2026, after reading study 963 and before fitting any detector. Local computation, $0. Exact-version predictions stay those of the 963 system chosen on calibration (equal mix of the hashed-feature network and the encoder). Only the accept or reject rule changes.

**Why.** At 90% known retention, the 963 rule keeps 99% of known SpeechMap replies and also keeps 87% of replies from families it never saw. One global cut spends nearly all its rejections on team coding.

**Rows for fitting.** Calibration only: known replies from SpeechMap, BullshitBench and team calibration questions; outside replies from the five SpeechMap calibration releases and the BullshitBench calibration questions. Muse Wonder rows in team calibration are a held family and are removed. Sources, and releases within a source, get equal weight.

**Rules compared.**
1. 963 rule: none-of-these probability, one cut.
2. Logistic regression on score summaries: none-of-these, top, margin and entropy for each model, family confidence, agreement between the two models, reply length.
3. Gradient-boosted trees on the same summaries.

Each is tried with one cut, and with a cut that varies smoothly with reply length and code or symbol share (linear 10% quantile regression on known replies, sources equal). Neither uses source names.

**Choice.** Five folds. Known replies are split by question and outside replies by release, so every outside score comes from a detector that never saw that release. Cuts are set on out-of-fold known scores for 90% retention with sources weighted equally. Lowest mean out-of-fold false acceptance over the two outside sources wins.

**Tests.** The 963 tests, which have now been read and count as development evidence. Then the eight releases in `CONFIRM`, downloaded only after the rule is committed, and scored once for both the 963 rule and the chosen rule.

**Promotion.** The installed default changes only if accuracy on independent sources does not fall against 954. Study 963 already fails that on AgentLogs (5/33 against 10/33), so 964 cannot promote by itself.
