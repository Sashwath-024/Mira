# Study 975: a better Ask mode, tested on lists from another source

Part 1, written before any of the new lists was scored.

New lists, none of them in the Dubias reference file, its earlier versions or the 974 test:

- ModelTrace (MIT, commit 9dfc8ae9e6a1): 1,237 lists. GPT came through a Codex subscription at thinking levels from low to ultra, and Claude through another reseller. 625 are for development and 612 are reserved.
- Dubias raw collection archives (release archive-2026-12-05, checksums verified): 237 accepted lists that never reached its files. All reserved.

Reserved ModelTrace settings: environments 03, 04, 07, 08, 11 and 12, and web prompts 04, 05 and 06. `mira/ask/extra975.py` holds the split. The reserved lists were counted, and compared with known lists to remove duplicates. Nothing else about them has been looked at.

No free Kimi K3 or K3.1 Pro lists with thinking on were found. The reserved lists cover GPT and Claude among the listed models, so they cannot show progress on Gemini, Kimi, Qwen or DeepSeek.

The replaced batches and the evaluation set used by 974 are spent as tests and may now be used for development.

Part 2, locked after development and before the reserved lists are scored.

What changed from 974 (`mira/ask/decide975.py`, `model975.json`, `cuts975.json`):

1. Training also uses the spent 974 test sets, the source's own research runs and the development half of ModelTrace.
2. Thinking harder changes GPT lists in a similar way from version to version. That shared change is now down-weighted.
3. Computer-made random lists are two classes of their own, replacing the hand-set check on repeats.
4. A name now needs the scores to look like a real list of that model compared with every other model. The old rule asked for a fixed lead over unlisted models.
5. A short list holds every listed model within 4 points, or within 30% of the usual gap. The cut-offs aim for at most 5% of unlisted models given a listed name with one list, and 3% with two or three.

In development the thinking change seen in GPT was unrelated to the one in Kimi K3.2 Flash (cosine about 0). Real Kimi lists with thinking on are still needed.

Test, run once with `mira/ask/test975.py`: old and new rules on the same reserved lists, in groups of one, two and three from the same model, thinking level and prompt setting. A third version trained without ModelTrace shows what is left when the source is entirely new. 300 fresh computer-made sets are scored as well.

The page changes only if all of these hold for 975:

- with three lists and with one, more listed models get a right exact answer or short list than under 974 on the ModelTrace half
- wrong names for listed models stay at or below 3% with three lists and 5% with one
- unlisted models in the archives are given a listed name no more often than under 974, or in at most 5% of cases
- at least 90% of single computer-made lists are called computer-made
