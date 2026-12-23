# 969 • exact version, company only, or unknown

Locked 23 December 2026, after study 968 and before collecting or fitting. Local computation, $0. Exact version stays the main measure.

**Why.** The candidate system answers with an exact version or nothing. On Pareto Rail it had the company right for 58 of 60 replies and the version for 33. Many replies it rejects come from older releases of the six listed companies, where the company is a right answer.

**Answers.** One of three. *Exact* names one of the 32 versions. *Company* names OpenAI, Anthropic, Google, Moonshot, Alibaba or DeepSeek and says the version is unsure. *Unknown* says neither. For an unlisted release of a listed company, *company* is right and *exact* is wrong. For any other company, both are wrong.

**Data.** Calibration adds two sources. New SWE-rebench runs on instances never used in training (CC BY 4.0) supply coding by listed and unlisted releases, though the repository type was seen in training. tau2-bench conversations (MIT, `e9a019e2`) are new to MIRA. The undated Qwen 3.8 Max is left out. Neither source trains the version classifier.

**Final tests, downloaded after the choice is committed and scored once.**
1. ProgramBench Pro (Apache-2.0, `730bf514`), visible coding messages from 21 configurations. Seven listed versions, three other companies, and Qwen 3.8 Max, which is undated and counts only for the company. Only file layout and message lengths were looked at.
2. `CONFIRM4`, 15 SpeechMap releases absent from every MIRA source so far, ten from the six companies and five from others.

SMB Bench was considered and dropped. Its runs hold almost no visible messages. Its card also asks that it never be used for training.

**Classifier.** Versions come from the frozen 966 mix. A new network on the hashed features learns the company, using the maker of every training reply, including unlisted releases. The company answer uses the family mass of the 966 mix, the new network, or their average, whichever has the highest mean calibration accuracy on replies from the six companies.

**Rules.** Two boosted-tree models on the 967 summaries plus the company scores. One estimates whether the exact version is right, the other whether the company is right. Five folds. Known replies split by question, unlisted by release, other companies by company. In each source, listed replies weigh one half, unlisted releases of the six companies one quarter and other companies one quarter. Sources weigh equally. Terminal-Bench informs the fit but not the cuts.

**Cuts.** The exact cut is the lowest at which 80% of exact answers are right out of fold. Among the remaining replies, the company cut is the lowest at which 80% of company answers are right.

**Report.** Exact right and wrong, company right and wrong, and unknown, separately for listed, unlisted same-company and other-company replies. The 967 rule is scored next to it. Intervals resample ProgramBench tasks. Earlier tests are development evidence.
