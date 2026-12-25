# Study 986: first fair test on fresh replies, Claude only

Locked on 24 December 2026, before any of these replies was made. The coordinator approved the 20 runs because the owner asked not to be waited for.

**Replies.** Four Claude models run as Claude Code helpers: Haiku, Sonnet, Opus and Fable, five times each, 20 in all. Each helper starts fresh and gets the page's question unchanged, nothing else. The version is read from the run's own log, not assumed. None is repeated or replaced. A reply made with a tool, or with under 165 usable numbers, is counted as failed.

**Rules.** The live ones, unchanged: `mira.ask.decide978.name` with `mira/ask/page/model.json`, sha256 starting `e95f8cf92e1452bb`.

**Scoring, once.** Each reply alone (20), the first three of each model (4), all five of each model (4). Answers: right version, short list with it, right company, unknown, wrong name, computer-made. A version MIRA does not list counts as an outsider.

**What it can show.** Claude only, in a setting that is not in the training lists. Helpers get Claude Code's instructions, so this is not the normal chat app. It counts towards nothing in study 981.

**Expected.** Study 980 gives Claude about 60% with three replies on a hidden route, with nearly all misses unknown.
