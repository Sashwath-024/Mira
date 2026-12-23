# 965 • coding replies from many publishers

Locked 23 December 2026, after listing datasets and sampling model names, before collecting or scoring replies. Local computation, $0.

**Why.** Study 963 fell from 15/33 to 5/33 on AgentLogs. Its encoder was trained on SpeechMap and BullshitBench only and never saw a coding reply. The 964 filter had one coding source for calibration.

**Source.** Public Hugging Face datasets tagged as agent or coding sessions, not gated, changed since 15 August 2026, licensed MIT, Apache-2.0, BSD, CC0, CC BY, CC BY-SA or ODC-BY. A sample of session files had to name a listed model. Each dataset is pinned to its revision. Text stays local and only counts are published.

**Replies.** Claude Code, Codex and Pi session files. Final replies only, with a normal stop and no tool call. Claude labels need a native message ID. Codex labels are the configured model with the OpenAI provider. Pi labels need a recognised provider. Existing masks for names, paths, contact details and keys apply. These labels are recorded by the publisher and not independently attested. RISEN Lab is excluded, since AgentLogs is a test.

**Split by publisher.** Hash of the owner name: 55% train, 15% calibration, 15% test, 15% final. Owners already used in earlier MIRA work go to training. A reply found in two splits stays only in the earliest of train, calibration, test, final. Any reply in an existing test set is dropped. At most 250 replies per owner and listed model, 60 per owner and other model. Held families and releases from 962 never train.

**Systems.** (a) the 963 mix, (b) hashed network retrained with the new training owners, (c) the 963 encoder tuned further on new training owners, team coding training turns and a balanced sample of its earlier data, (d) mixes at 0.35, 0.5 and 0.65.

**Choice.** Highest mean exact accuracy over four calibration sources with equal weight: SpeechMap, BullshitBench, team coding, new owners (owners weighted equally). The 964 filter recipe is refitted with new-owner calibration replies as a fourth source, known and outside. Cut at 90% known retention, sources equal.

**Tests.** Earlier tests are development evidence. Test owners are read once per system. Final owners are scored once, for the 963 and 964 system and the chosen system, after the choice is committed. Report owner-weighted and pooled accuracy, a constant-guess baseline, family accuracy, coverage and false acceptance. Intervals resample owners.

## Amendment 1, before any scoring

The first collection gave 1,367 replies. Calibration had 51 replies from two owners and no outside replies, too few to choose anything. No reply was scored and final labels were not read. Changes:

- Three more session formats: Antigravity steps marked done with no tool call, event timelines in which every usage record names one model, and generic message logs that name the model on a reply without a tool call.
- Narration of 200 characters or more written alongside a tool call is added to training only.
- Datasets from the same licensed list whose samples named only unlisted releases are added, at most 150, to supply outside coding replies.
- Owners not used before are split 40% train, 20% calibration, 20% test, 20% final.
