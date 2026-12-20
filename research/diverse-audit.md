# Audit addendum before outcome scoring

The projection audit shows shared generic short replies in some splits. Keep the prespecified denominators intact. Add a descriptive comparison on known replies with no exact normalized string or full neural input match in training, and on short vs longer replies (20-word boundary). Count the maximum number of labels consistent with a deterministic classifier for identical masked input strings in each held set. This is an in-sample upper bound only. No changes to fit, ranking, calibration or winner criteria.

The training receipt's seed 71291 controls sample ordering. The GPU setup function actually uses torch.manual_seed(42) for initialization and dropout, as in the parent. Reproduce both. Full token audit also checks the inherited checkpoint's fit, validation and calibration strings. Five-way predictions for Mer must replay all original 61 hits in aggregate. Keep out-of-domain sources separate and include invalid slots.
