# Real project conversations • evidence quality and retention

[Expanded training results](team949.md) · [Matched application results](paired952.json) · [Original research baseline](neural944.md)

**Keep the original default.** Expanded returns more names. Its errors on independently labeled older versions increased substantially. Both versions remain exploratory. No new human chat with independently attested serving versions was found. No real-work records in this follow-up entered training.

## Evidence tiers

The [AgentLogs dataset by RISEN Lab](https://huggingface.co/datasets/risenlab/agentlogs/tree/26d873c4774c19038b3bfe53acf5931bf5d5798f), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), records public software work. We used the pinned release's metadata to select a sample of GPT-heavy partitions. Among 470,122 sessions with recognized labels, 987 carried GPT-6 Astra, 192 Luna and 106 Sol. No Gemini 4 session ID was found in the model column. The label describes the session configuration. Individual calls can use other models.

- **Strict full messages.** We inspected ranges in every fourth partition and verified 16 complete partition hashes. No record met all reply-model, stop and complete message requirements. This says nothing about the other 489 partitions. [Plan](../research/agent950.md) · [Label inventory](agent950-labels.json) · [Selection](locate950.json) · [Counts](project950.json).
- **Final streaming records.** In the five most GPT-heavy selected files we checked a single visible stopped assistant delta, without tools, conflicting model evidence or another row with the same response ID within the session. We excluded boundary sessions and did not join fragments. A single logged delta may itself be incomplete. We limited older controls to 100 per file per tier. The data included 500 older answers with matching message and session labels. All 152 candidate stopped GPT-6 deltas carried an explicit unknown response model. After filters, 89 remained with session labels only. They were kept separate. [Plan](../research/delta951.md) · [Audit](delta951.json).
- **Research logs without stop flags.** Nine files from the earlier [public research corpus](work935.md) yielded five usable Gemini Neon replies from three files. These carry explicit message IDs for the version and are immediately followed by a user message. The log does not prove successful completion. The 237 filter events include unsupported content and do not represent 237 proven complete answers. All five examples are exposed research diagnostics. [Plan](../research/neon952.md) · [Pinned sources, licenses and results](neon952.json).

The first session lookup accidentally stored duplicate keys in the model column. No classifier used this invalid lookup. We stopped the first metadata scan, verified the rebuilt labels against aggregate counts, checked the key arrays for equality and removed only the redundant file. [Incident receipt](agent950-invalid-index.json) · [Recovery](../research/agent950-recovery.md). Selection used dates and recorded labels only. Range inspection guides sampling, and the full files used for scoring were digest-checked. No raw messages, project paths from records, user identities, hidden reasoning or log archives were retained. Content masks are heuristic and cannot certify de-identification. Features and session links remain private.

## Full system comparison

| Sample | Original | Expanded |
|---|---:|---:|
| Exact matches before rejection, session labels only |30/161|72/161|
| Known replies retained |83/161|124/161|
| Correct among those retained |16/83|56/124|
| Older replies accepted, session labels only |74/373|140/373|
| Older replies accepted, matching message labels |45/500|144/500|
| Exact Gemini Neon before rejection, stop unavailable |0/5|1/5|
| Gemini Neon retained |1/5|3/5|

The 161 targeted answers came from 161 distinct sessions. Of the 72 matches, 59 were Astra, eight Sonnet 5 and five Opus 5.5. Arithmetic mean per-version recall increased from 22.9% to 33.4%. Both classifiers missed all 12 Sol, six Luna and 21 Opus 5 session labels. At retrospective equal retention of about 85%, the original screen accepted 165/373 older session labels versus 159/373 expanded. This small difference is not proof of superiority. Comparing the installed cutoffs, the expanded model makes more wrong assignments to unknowns. A session label is never used as an input feature.

For identification on genuinely unseen model versions the strongest missing evidence is a matched sample of independently labeled replies from multiple users and wrappers. Future tests should collect completed answers with per-response requested and returned IDs plus provider, date and stop reasons. Keep unknown versions and current known versions in the same client and time period. A new provider's data should be reserved for validation before trying further threshold changes.

## Reproduction

Use the prepared [949 setup](team949.md) and public HTTPS access. The check streams several GB across pinned files while keeping only compact private features and counts. Run in order. Metadata mirror failures can invalidate exact replay. No paid APIs, online inference or user uploads. The older 944 project controls and 949 classifier scores remain unchanged. AI-assisted engineering and independent agent review covered joins, filters, assumptions and splits.

```powershell
.\.venv\Scripts\python.exe -m mira.unified.agent950
.\.venv\Scripts\python.exe -m mira.unified.locate950
.\.venv\Scripts\python.exe -m mira.unified.project950
.\.venv\Scripts\python.exe -m mira.unified.delta951
.\.venv\Scripts\python.exe -m mira.unified.neon952
.\.venv\Scripts\python.exe -m mira.unified.audit952
```

Additional sources reviewed but excluded include [Agent Arena 10K](https://huggingface.co/datasets/lmarena-ai/agent-arena-10k), where prompt licensing does not establish training rights for model outputs and session routing does not establish per-answer provenance, and [LogitPing](https://github.com/logitping/logitping/blob/main/docs/bank.md), a numeric probe bank. No live Arena interactions or anonymous label inference.
