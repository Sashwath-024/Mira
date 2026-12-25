# 996 • straight quotes without the chats

Written 24 December 2026, after the frozen comparison of 995 was read and before its film answers were rescored. Local computation, $0.

**Why.** 995 changed two things from 991: it straightened typing marks, and it kept the chats, company weights and encoder of 993 and 994. It gave outsiders 763 wrong names against 609 for 991. Study 994, with the same chats and no straightening, gave 775. So the extra wrong names probably come from the other changes and not from the quote marks. 996 tests that.

**One change from 991.** The `quotes` form of 995 in training and in use. The training rows are those of 991 with no chats. The 991 encoder continues for one epoch with its own weights, and the Markdown copies of 993 are switched off. The version and company networks are refitted on the same rows. The filter is refitted on the 992 calibration sources in that form.

One difference cannot be removed: the encoder gets one more epoch than 991, so a small change may come from that.

**Conditions.** The same as 995, on the same sets. The worst of the three readings gains at least 5 points, the text as it is loses at most 2, SpeechMap loses at most 5, and outsiders get at most 10% more wrong names. Only if all four hold are the LinkedIn drafts opened, once. There, 996 may lose at most 2 points of right company against 991.

**Known weakness.** These held sets have now judged 994 and 995 too, so passing on them is weaker evidence than it looks. The sealed drafts are the clean test. The film answers stay an exposed check and decide nothing.

**If it fails,** the straightened form is not tried a third time on these sets.

## Paused on 24 December 2026, 23:43 IST

The laptop was shut down at the owner's request. No result of 996 had been computed or read, and nothing was lost.

| Part | State |
|---|---|
| Encoder, one epoch | finished, saved |
| Version networks | finished, saved |
| Company networks | finished, saved |
| Reading the test sets with the new encoder | 49 of 54 saved |
| Comparison with 991 and the four conditions | not started |

The five sets left are `held pyrod3v` straight, `held gridexis` curly and straight, and `SpeechMap` curly and straight.

**To resume** on the laptop, with nothing else on the graphics card, run the command below. It picks up the saved sets, reads the last five and writes `reports/tiers996.json`. Do not run `--encoder` or `--version` again.

```
PYTHONPATH=data/atlas-gpu PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 .venv/Scripts/python.exe -m mira.unified.study996
```

Commit that file as the freeze before anything else. Open the LinkedIn drafts only if all four conditions hold: first `python -m mira.unified.collect994 --final`, then `study996 --final`. The conditions above do not change. If only the condition on unchanged text is missed, that is reported as a miss, and any new rule goes into a new plan first.

The weights, features and replies stay on the laptop, so the comparison cannot be finished anywhere else.
