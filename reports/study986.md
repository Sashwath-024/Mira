# Study 986: the first fair test, on fresh Claude replies

24 December 2026. $0. Rules and model locked first ([plan](../research/study986.md)), scored once.

**Result.** On 15 fresh replies from three Claude models, the live rules named the exact version 14 times, the company once and nothing wrong.

| Model | One reply, 5 each | First three together | All five together |
|---|---|---|---|
| Claude Haiku 5.5 | 5 exact | exact | exact |
| Claude Sonnet 5.6 | 4 exact, 1 company only | exact | exact |
| Claude Opus 5.6 | 5 exact | exact | exact |

The replies came from Claude Code helpers. MIRA's lists for these three models came through OpenRouter, ModelTrace and Dubias's held-out set, none marked as Claude Code.

**Two departures from the plan.**

- Five replies from Claude Fable 5.2 were planned. The service refused all five because that model needs paid credits, so 15 of 20 were made. They were not replaced.
- The versions were to be read from each run's log. The logs are not kept on this machine, so the labels rest on the model setting (Haiku, Sonnet, Opus) and the versions the tool documents for them. The replies were copied from the messages by the same Claude that ran the test. One Haiku reply had 200 numbers instead of 300 and counts as it is.

**Limits.** One company, one setting, 15 replies. Helpers are not the normal chat app. With 14 of 15, the true rate for single replies here could be anywhere from about 70% to nearly 100%. The replies stay out of git and are now used up as a test.
