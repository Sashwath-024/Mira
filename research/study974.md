# 974 • Ask mode with four answers

Locked 23 December 2026, before any test list is read. Cloud CPU, $0. Follows [973](../reports/study973.md).

**Answers.** Exact version, short list of two or three versions, company only, unknown. GPT-6 Astra and GPT-6.1 Sol are one answer. Rules are in `mira/ask/decide.py`, cut-offs in `mira/ask/cuts974.json` and weights in `mira/ask/model974.json`. All three are fixed by this commit.

**How the cut-offs were chosen.** Only on the current Dubias reference file, with the prompt setting left out and a quarter of the unlisted models left out in turn. The aims are in the code. A first set of aims for three lists was replaced because it gave fewer names than two lists. No list from the owner was used in fitting or choosing. Their first eight lists had been scored under 973, so they are not a fresh test. They gave the idea of a short list.

**Test, scored once.** Replies in the git history of `data/unified_reference.jsonl` whose number list is not in the current file. These are batches the source later replaced, mostly from other routes or dates. Only commit titles and the change log were read before this lock. Groups of one, two and three lists share model, batch route, setting and prompt environment, as in 973. If the source keeps a separate set of evaluation replies, it is scored the same way and reported apart.

**Limits known now.** Prompts are the same as in training. Some batches were replaced because the source doubted their route, so a miss can be a wrong label. Few listed models may be covered. API replies only, not chats.

**Report.** All four answers for listed models, older releases and other companies, by model. The owner's eight lists are shown apart as an exposed check.
