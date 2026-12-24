# Study 1100: teach Ask mode Kimi K3.1 Pro from the real app

24 December 2026. $0. [Plan](../research/study1100.md) locked before scoring; numbers in `score1100.json`.

**Result.** The taught rules did better on the test, but narrowly failed the harm check, so the page was not changed.

All six lists were complete, 300 numbers each. The label "Kimi K3.1 Pro" was assumed, and the owner has been asked to confirm it.

| Test | Live rules | Taught rules |
|---|---|---|
| Reply 1 | unknown | unknown |
| Reply 2 | "Kimi K3 or SWE-2.1" (wrong) | K3.1 Pro, or Kimi K3 or SWE-2.1 |
| Both together | "Kimi K3 or SWE-2.1" (wrong) | K3.1 Pro, or Kimi K3 or SWE-2.1 |

Two replies can't give a rate. Under the locked study 981 test, which uses the live rules, these count as one unknown and one wrong name if the label is right.

**Harm check**, listed models in cross-validation:

| | One reply, live | One reply, taught | Three replies, live | Three replies, taught | Limit |
|---|---|---|---|---|---|
| Right version or short list | 76.9 | 76.8 | 90.65 | 90.10 | down 0.5 |
| Wrong name | 2.7 | 2.7 | 0.86 | 1.39 | up 0.5 |

The other 22 lists already scored (real chats and Claude helpers) got the same answers as before.

**Cause.** Four of eight held-out groups labelled Kimi K3 with thinking on are now called K3.1 Pro. The two look alike once both have thinking on. Under the live rules the four new learning replies were all unknown, with "Kimi K3 or SWE-2.1" first or fourth among the listed models. So it is also possible that the chats came from Kimi K3, which is why the label matters.
