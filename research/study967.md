# 967 • a filter that hard sources cannot loosen

Locked 23 December 2026, after study 966 and before fitting. Local computation, $0. Exact-version predictions stay those of the 966 mix. Only the accept or reject rule changes.

**Why.** The 966 cut had to keep 90% of known replies averaged over five sources. Known and unlisted replies on Terminal-Bench are almost inseparable (area under the curve 0.58, against 0.92 to 0.98 elsewhere), so the shared cut fell and let more unlisted replies through everywhere.

**Rules compared.** Boosted trees and logistic regression from 964, fitted on all five calibration sources. Three input sets: the 966 summaries, the 965 summaries, and both together. The cut keeps 90% of known out-of-fold replies over SpeechMap, BullshitBench, team coding and new coding owners, equally weighted. Terminal-Bench has no say in the cut, and the share of its known replies kept is reported.

**Choice.** Lowest mean out-of-fold false acceptance over SpeechMap, BullshitBench, coding owners and Terminal-Bench outside replies. Held releases are excluded from fitting and choice.

**Tests.** Earlier tests are development evidence. Ten releases in `CONFIRM2`, none of which appears in any earlier MIRA training, calibration or test set used here, are downloaded after the choice is committed and scored once with the 965, 966 and chosen rules. They come from SpeechMap, so they cannot confirm coding behaviour.
