# Review of the scoring code of studies 995 and 996

24 December 2026. Read only: `study996.py`, `fit995.py`, `score995.py`, `form995.py` and what they call, on main at `e842fb2`. Nothing was run on the laptop's data. **No mistake was found that would make the 996 comparison wrong.** Two differences from the plan can change how it is read.

## Can change the reading of the result

1. **The networks do not use the rows of 991.** `fit995.version` and `fit995.company` use the encoder's list (`encoder991.training`): a 30,000-row sample of the older data plus the newer sources. The networks of 991 used all older banks (`train962.training`, `net990.Data`). Rows whose company is unknown to the encoder list (`trace`, `team`) also drop out of the company networks. So 996 changes the quotes **and** gives the networks fewer rows. `form995.json` lets us size the quote part: on the same rows, company networks score 50.3% on unchanged text without straightening and 48.3% with it. So quotes cost about 2 points there. Any larger loss in 996 comes partly from the rows or the extra encoder epoch.
2. **The filter of 991 is fitted on other sources.** `old` uses `score991.CALS`, `new` uses `score992.CALS`, which adds `essay dev`, and leaves out the Kimi rows of `prv cal`. The company cut fell from 0.48 to 0.28, 0.32, 0.15 and 0.20 in 992, 993, 994 and 995, and outsiders named rose each time, whatever else changed. So part of the rise from 609 to 763 may be the filter's calibration and not the new reader. The 996 plan names only the extra epoch as a remaining difference.

**A cheap check for both, reported beside the result and never in place of it:** score 991 once more with `t9.system(s2.quiet(d),s2.CALS,"991",…)`. Its outsider count is the fair one to set next to 996. This does not change the conditions of 996.

## Small

3. `fit995.company` refits the company networks when a new set arrives, so `--final` scores the drafts with networks fitted again. Seeds are fixed, but GPU runs can differ a little, and the check on the cuts would not notice because older sets come from the cache. Score the drafts and one known set in the same run and compare that set.
4. `form995.bank` and the logits cache are matched by name and length only. 996 has its own cache folder, so nothing is mixed up now. Do not reuse the names with other texts.
5. `score995` does not check the 2-point mark on the LinkedIn drafts. It has to be worked out by hand from `extra.linkedin`.
6. `essay dev`, `prv cal`, `mix cal`, `lhtb cal` and `tau` are in the filter's calibration and also held sets. The recall conditions use the best guess without the filter, so they are not touched.

Checked and fine: Roller is left out for WildClawBench in both, the straight form is used in training and in every reading, the caches, weights and report of 996 are separate, 991 must be reproduced to 1e-6, and `--final` refuses to run unless the conditions are met.
