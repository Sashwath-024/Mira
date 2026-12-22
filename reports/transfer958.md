# New single-reply tests across eight versions

**Keep the existing default.** The new samples contain 74 enrolled replies across eight exact version IDs plus 1,440 controls. The model ID is recorded by the publisher or harness. This is not independent backend attestation. These samples are software work, research sessions and controlled tasks. No estimate of consumer chat accuracy or reasoning effort follows. All are development evaluations of frozen classifiers. No training, paid calls, private uploads, sealed tests or app changes.

## What worked and what failed

| Source | Known | 949 exact | 954 exact | 949 family | 954 family | Known kept by each screen (949 / 954) | Correct after respective screen (949 / 954) |
|---|---:|---:|---:|---:|---:|---:|---:|
| AgentLogs, Opus 5 and Sonnet 5 | 33 | 2 | 10 | 33 | 32 | 24 / 24 | 2 / 9 |
| Research, Opus 5.5 and Fable 5.2 | 26 | 16 | 15 | 26 | 26 | 25 / 25 | 16 / 15 |
| Neon, Haiku 5.5 and Sonnet 5.5 | 5 | 0 | 0 | 4 | 5 | 5 / 4 | 0 / 0 |
| GPT-6.1 Sol | 10 | 0 | 0 | 3 | 6 | 1 / 1 | 0 / 0 |

[Paired results](check957.json) · [GPT results](check958.json). The joint field crosses both identities with both gates. Gate-level correct always holds 949 identity fixed. On AgentLogs selective accuracy among retained known replies went from 2/24 to 9/24 at 72.7% known coverage. Including accepted outsiders in this deliberately imbalanced sample, only 9 of 161 names returned by 954 were correct. Neither this precision nor the sampled class balance represents deployment.

[AgentLogs](project953.json) from [RISEN Lab, CC BY 4.0](https://huggingface.co/datasets/risenlab/agentlogs/tree/26d873c4774c19038b3bfe53acf5931bf5d5798f) yielded 1,473 stopped single records across 1,339 sessions from 12 hash-verified partitions. Matching assistant and session versions were required. Single logged chunks may omit earlier material. The 33 target replies span 27 sessions. The paired session bootstrap interval for the exact accuracy gain was +11.1 to +39.4 percentage points. [Frozen false accepts](transfer953.json) fell from 460/1,440 to 137/1,440 (31.9% to 9.5%). With thresholds retrospectively set for 24 known retained, the counts were 326 and 130. All eight outside labels appeared in 954 negative training on separate sessions from this publisher. The [earlier cross-source results](conditional954.md) worsened. No evidence here resolves rejection of completely unseen models.

## Acquisition audit

- The pinned GitHub recursive listing yielded ten complete all-version groups, all previously used. Four partial groups were excluded. The listing is truncated.
- [First search](search956.json) and [remaining search](search957.json) list publisher IDs, revisions, licenses, sizes and hashes. The search scheduled 300 and 525 cards, including failures, and also consulted the prior survey. Candidate counts are not counts of usable responses. The first pass reviewed 450 files after keyword screening. The stricter disclosure check came after candidate extraction on that pass. Wording filters cannot guarantee anonymization. The subsequent pass checked disclosures before extraction. Only aggregate reports and public credits enter Git.
- [52 preliminary candidates](collect956.json) yielded [26 strict records](strict956.json) across four files. Two replies shared prior owners and two shared paper IDs, possibly the same two. [Supplement](receipt957.json) rechecked eligible projects alongside 350 additional files. Three [Gemini Neon replies](https://huggingface.co/datasets/pilot4532/mosaic-camelyon16-repro-trace) linked provider metadata, response ID, metrics and stop. Applying common masking recovered these from the preliminary pool. All three came from one file. Two Claude replies came from the previously exposed one-shot 3D benchmark. One file failed parsing. Five eligible context logs supplied no explicit GPT receipts. A subsequent guard excludes intermediate final-event evidence. No GPT receipt was present even before that guard.
- Rewritten trajectories were excluded. Their attribution led to [original coding runs by omgisgithub, MIT](https://github.com/omgisgithub/chinese-ai-cheaper/tree/2f0f31abab2b0443995bc227b42f2e0902471f73). [Sol checks](sol958.json) retained 10/18 files across four tasks after provider, version, final stop, native response ID, success, masking and duplicate checks. No other source supplied outsider tests in this follow-up.

The next comparison needs GPT and Gemini on shared tasks alongside other versions, including never-fitted releases. Keep these exposed files out of fitting. Prioritize exact provider receipts and task diversity over repeated outputs from the same project.

## Replay and limits

AI-assisted implementation with independent agent review. [953 protocol](../research/project953.md) · [956](../research/search956.md) · [957](../research/search957.md) · [958](../research/sol958.md). Use the existing project environment. The local score replay is `.\.venv\Scripts\python.exe -m mira.unified.check957`. For acquisition use mira.unified modules project953, unseen954, search956, collect956, strict956, search957, receipt957 and sol958 in sequence. Search indices are local, immutable caches. Live search ordering and card availability can change. Do not overwrite pinned studies on refresh. Model fingerprints and hashed groups stay local. No raw conversation files retained.
