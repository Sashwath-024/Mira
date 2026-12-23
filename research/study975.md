# Study 975: a better Ask mode, tested on lists from another source

Part 1, written before any of the new lists was scored.

New lists, none of them in the Dubias reference file, its earlier versions or the 974 test:

- ModelTrace (MIT, commit 9dfc8ae9e6a1): 1,237 lists. GPT came through a Codex subscription at thinking levels from low to ultra, and Claude through another reseller. 625 are for development and 612 are reserved.
- Dubias raw collection archives (release archive-2026-12-05, checksums verified): 237 accepted lists that never reached its files. All reserved.

Reserved ModelTrace settings: environments 03, 04, 07, 08, 11 and 12, and web prompts 04, 05 and 06. `mira/ask/extra975.py` holds the split. The reserved lists were counted, and compared with known lists to remove duplicates. Nothing else about them has been looked at.

No free Kimi K3 or K3.1 Pro lists with thinking on were found. The reserved lists cover GPT and Claude among the listed models, so they cannot show progress on Gemini, Kimi, Qwen or DeepSeek.

The replaced batches and the evaluation set used by 974 are spent as tests and may now be used for development.
