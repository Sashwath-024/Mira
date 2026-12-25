# Study 989: quote marks, and extra Kimi replies from one place

Locked 24 December 2026, before any scoring here. Cloud only, $0. Two questions from the laptop thread's study 995.

**Shared setup.** Study 987's usual classifier, names masked, formatting marks removed. Main training text is BullshitBench's training questions, up to 1.5 million characters per company, versions in turn. Every company gets equal total weight.

**A. Quote marks.** Train once with quotes as published and once with all made straight. Score DeseretBench (new publisher) and BullshitBench's 35 test questions. The as-published model is also scored with every apostrophe and quote made curly, and with every one made straight, as an app might do. Reported: company right averaged over companies, and Claude alone. Straight counts as better if it beats as-published on DeseretBench with a 95% range above zero. The curly and straight versions show how fragile the as-published model is.

**B. Extra Kimi.** Quotes straight. Add Kimi replies from one other publisher, and look at a third:

- add Econ Beliefs Kimi (K3 and K2.6, four reasons joined), score DeseretBench;
- add DeseretBench Kimi (K3), score BullshitBench's test questions and Econ Beliefs.

The extra rows make up 0, 5, 50 or 90% of Kimi's weight, or their natural share by count. A last version adds every company's rows from that publisher at their natural share. Reported: share of other target companies' replies called Kimi, Kimi right, and the average. A lean exists if the natural or 50% share raises "called Kimi" over 0% by at least 3 points in at least two of the three tests. A fix works if it brings the rise down by at least half.

DeseretBench is fitted here for this comparison only; no weights are kept.

**Limits known now.** The laptop's extra chats are other text and probably far more of it. DeseretBench has one Kimi version, no GPT, and has been scored before. This can show whether the mechanism exists, not prove it is the laptop's cause.
