# 971 • several replies from one session

Locked 23 December 2026, after study 970 and before any combined score was computed. Local computation, $0. Nothing is trained.

**Question.** Does MIRA name the version or the company more often when it reads 1, 2, 4 or 8 messages of the same session together?

**Sessions.** Kept whole, one session is one test unit. Only sessions with at least eight distinct visible messages of 40 characters or more after cleaning count, so every size uses the same sessions. This drops short sessions, and results may not hold for them. Listed versions only, at most 120 sessions per version and source.

**No leakage.** The 966 version mix and the 969 company network were trained on none of the three sources: ProgramBench Pro, Longtail-SWE and Embodied First Exam. The 970 versions were trained on the first two, so they are scored on Embodied First Exam alone. That source is used for testing only. All three have been looked at in earlier studies with single messages. No setting is chosen from them here, but this is not a fresh final test.

**Combining, fixed now.** Average the log probabilities of the messages and take the highest. As a second way, join the messages into one text and score it once.

**Picking messages.** Main: eight messages drawn at random, then the first 1, 2, 4 and 8 of a random order, averaged over ten orders. Second: the longest messages first, since a person may paste the longest replies.

**Report.** Exact version and company, separately, for each source and size, averaged over versions and over sessions. Paired gains from one to eight messages with intervals that resample tasks. Also the share right among the more confident half of sessions. A constant guess is shown.
