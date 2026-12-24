# 993 • replies with the formatting marks removed

Locked 24 December 2026, before any reply was scored without its marks. Local computation, $0.

**Why.** On copied app answers 991 had the right company for 322 of 1,078. Counts made after that test show the answers are long, have several paragraphs and carry almost no Markdown. Training replies of that length nearly always have Markdown. The film answers raised the question, but they take no part in training, calibration or any choice here.

**Removing marks.** `plain` in `mira/unified/plain993.py` drops heading signs, bold, italics, bullets, list numbers, quote signs, code fences, table rules and link targets, and keeps the words and line breaks. It is written from what a browser copies, not fitted to the film answers. Replies with a code fence are left alone.

**Step 1, measure.** 991 reads SpeechMap test replies and the SpeechMap and BullshitBench calibration replies twice, as they are and plain. If company accuracy or version accuracy falls by 5 points or more on the SpeechMap test, step 2 runs. Otherwise the idea is dropped and the study ends.

**Step 2, train.** The 991 encoder continues for two epochs on the 991 rows. Each time a reply with marks is drawn, it is made plain with probability one half. The version and company hashed networks are refitted with one plain copy of each such row in the encoder's training list added, as separate sources.

**Choice.** Version: 991 or 993 at encoder weight 0.5, 0.65 or 0.8. Company: network, encoder or their average, for 991 and 993. Score: the 991 sources and plain copies of the SpeechMap and BullshitBench calibration replies, by the 992 rules, with the plain copies as a third group next to coding and everyday text for the company. At most 2 points may be lost on the original SpeechMap and BullshitBench calibration replies. The filter is refitted with the plain copies added as calibration.

**Tests.** SpeechMap test replies, as they are and plain, with new makers as outsiders in both forms, and `CONFIRM4`. SpeechMap taught every model on other questions, so this shows the repair and not a new publisher. The film answers may be scored again after the choice is committed, marked as exposed. They cannot confirm anything alone.

**Adoption.** 993 replaces 991 as research candidate if plain SpeechMap gains at least 5 points on version or company, the original form loses at most 2, and outsiders in `CONFIRM4` and new makers get no more than 10% more wrong names than with 991.
