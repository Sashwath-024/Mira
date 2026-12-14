# MIRA
**Model Identification through Response Analysis**

Adaptive Black-Box Identification of Large Language Models Using Behavioural Fingerprinting

Start with the [Phase 0 decision](reports/phase-0.md), [76-row catalogue](catalogue/agent-2026-12-12.csv), [evidence key](catalogue/README.md), [literature](research/literature.md) and [living status](STATUS.md).

## Offline reproduction

From the repository root use CPython 3.11+ with SQLite 3.38+ and JSON support. Tested with CPython 3.15.3 and SQLite 3.53.4. No installation, network or secrets needed. In PowerShell use the full interpreter path if the Windows python alias is inactive.

```powershell
python -m unittest discover -s tests -v
python -m mira.plan
```

The planner validates this historical snapshot, allocates parent slots, fingerprints the inputs and computes hypothetical token charges. It never contacts a model. Values in configs/pilot.json describe an experiment design. No prompts or responses are bundled. The test suite creates the [MIRA-DB schema](mira/schema.sql) in memory. The synthetic fixtures make no statement about model behavior.

## Tracking

For each future experiment record the Git revision, configuration digest, source snapshot digest, seed, dataset version, raw data manifest digest and frozen group map. The plan hash covers config and group allocation. Use the run table for collection provenance, local ignored runs/ for private artifacts and research/ for reviewed summaries and failures. Enable foreign keys on every SQLite connection. Keep each dataset immutable after review. The SQL guards check inserts and declared statuses. They cannot authenticate a provider, verify a legal decision or protect against arbitrary database edits. Timestamp and near-duplicate checks belong in the future ingestion pipeline.

This is an offline foundation. There is no endpoint client, trained detector or application yet.
