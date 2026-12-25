# Study 981: fair test on new real chats, locked before any of them exist

Locked on 2026-12-23, before a single test chat was collected.

**What is tested.** The live rules, unchanged: `python -m mira.ask.decide978 name`, model file `mira/ask/page/model.json`, sha256 starting `e95f8cf92e1452bb`.

**Which chats.** Every list from a real chat app that arrives after this date, where the person saw the model's name in the app. Each must be a new chat with the page's question pasted unchanged. The eight chats already scored are out. Lists offered for learning are labelled as such before anyone scores them, and never move to the test.

**Scoring.** Each list alone, once. Where one model and setting has three or more, also the first three together, in the order given. Nothing is dropped except lists under 165 usable numbers, which are counted as "too short".

**What is reported.** Every answer, with counts of exact, short list, company, unknown and wrong.

- *Good enough to rely on:* at least 20 lists from at least 6 listed models, two thirds or more with the right version or short list, and at most one in ten with a wrong name.
- *Not good enough:* anything else. Then the page says so.

Wrong names count even if the app may have been serving a different version. Such cases get a note, not a correction.

**Note, 24 December 2026.** The first two test chats have been scored: Kimi K3.1 Pro on max, one unknown and one wrong name ("Kimi K3 or SWE-2.1"), and the two together the same wrong name ([study 1100](../reports/study1100.md)). The page then changed ([study 1101](../reports/study1101.md)), so chats after this date are scored with the model file starting `fda2f7ad7927df7d` and reported apart from those two.
