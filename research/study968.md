# 968 • unlisted replies from many more makers

Locked 23 December 2026, after study 967 and before collecting. Local computation, $0.

**Why.** The 967 filter names 30% of replies from ten fresh releases, up to 83% for one maker. It also throws away most correct answers on AgentLogs, 13 of 18.

**Data.** SpeechMap at the revision used in 962. `MAKER_TRAIN` releases join the none-of-these class on training questions. `MAKER_CAL` releases, from makers absent from `MAKER_TRAIN`, are used on calibration questions to fit and choose the filter. `CONFIRM3` has nine makers that appear in no MIRA source used in 962 to 967. They are downloaded after the choice is committed. The ten `CONFIRM2` releases are exposed and may be used. Held families and siblings stay held.

**Classifier.** Retrain the network with the added class rows. Continue the 966 encoder for one epoch on its earlier mixture plus the added rows. Mix at 0.65. Use it instead of the 966 mix only if mean exact accuracy on the five calibration sources falls by no more than 0.01.

**Filter.** Boosted trees and logistic regression on summaries of the chosen classifier and the 966 mix. Known examples are either all known calibration replies or only those named correctly. Five folds, known by question and outside by maker.

**Cut.** Keep 90% of *correctly named* known replies out of fold, averaged over all five calibration sources. This replaces the earlier rule of keeping 90% of all known replies.

**Choice.** Lowest mean out-of-fold false acceptance over SpeechMap, BullshitBench, coding owners and Terminal-Bench.

**Report.** Correct answers kept and lost, wrong names on known replies, and false acceptance, next to the 967 rule. Earlier tests are development evidence. `CONFIRM3` is scored once for both rules.

## Amendment 1, before `CONFIRM3` is downloaded

The locked cut gives Terminal-Bench an equal say, which 967 had already shown to loosen the filter. On calibration and earlier tests the chosen rule accepts more unlisted replies than 967. The choice stands and is scored as planned. So that a looser cut is not mistaken for a worse or better filter, two secondary comparisons of the 967 and 968 scores are added: area under the curve, and false acceptance when both keep 90% of known SpeechMap test replies. The same comparison on AgentLogs and BullshitBench is development evidence. Neither changes the choice.
