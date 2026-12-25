# Study 975: Ask mode answers far more often, with no more wrong names

Method and rules: [research/study975.md](../research/study975.md). Numbers: [test975.json](test975.json). The reserved lists were scored once, after the lock. GPT-6 Astra and GPT-6.1 Sol count as one answer.

## Reserved lists from ModelTrace

GPT through a Codex subscription at low to ultra thinking, and Claude through a reseller. Models on MIRA's list, groups of replies from the same setting:

| Replies | Rule | Groups | Exact right | Short list right | Company right | Unknown | Wrong name | Called computer-made |
|---|---|---|---|---|---|---|---|---|
| 1 | 974 | 596 | 283 | 51 | 11 | 235 | 14 | 2 |
| 1 | 975 | 596 | 501 | 51 | 11 | 29 | 4 | 0 |
| 3 | 974 | 187 | 60 | 45 | 2 | 79 | 1 | 0 |
| 3 | 975 | 187 | 178 | 6 | 2 | 1 | 0 | 0 |
| 3 | 975, no ModelTrace in training | 187 | 168 | 12 | 4 | 3 | 0 | 0 |

127 of the 187 groups are the joined GPT-6 Astra and GPT-6.1 Sol. On the other 60, 975 was exact for 51 and gave a right short list for 6. 974 managed 24 and 20.

## Reserved lists from the raw archives

- Listed models (Claude Opus 5.5, GPT-6 Luna, GPT-6 Sol): 62 of 62 single lists exact, against 57.
- Unlisted models: none of 175 single lists got a listed name or company. Under 974 one got a name and four a wrong company. These models had other lists in training, so this says little about models MIRA has never met.

## Computer-made lists

Of 900 fresh single random lists, 846 were called computer-made and 54 unknown. None got a name. 974 caught 899 but named one, and it also flagged two real GPT-6.3 Astra lists. Sets of two and three were all caught by both.

All four conditions in the lock were met, so the browser page now uses 975.

## Limits

- The test holds GPT and Claude only. For Gemini, Kimi, Qwen and DeepSeek there is cross-validation on development lists, not a fresh test.
- In that cross-validation, with every model weighted equally, whole unlisted models were given a listed name in about 3% of cases with one or two lists and 1% to 3% with three. Listed models came out as unknown in 23%, 13% and 12% of cases with one, two and three lists.
- No free Kimi K3 or K3.1 Pro lists with thinking on exist in the sources searched. The thinking change in GPT did not carry over to Kimi K3.2 Flash. Both Kimi chats seen so far still come out as unknown.
- Eight chat lists were looked at before the lock but not used to choose anything. Claude Opus 5.6 moved from unknown to exact. The three GPT-6.3 Astra lists together moved from a short list to company only.
- These reserved lists are now spent.

Next: Kimi lists from real chats, and a fresh test on real chats.
