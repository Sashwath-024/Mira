# What recent reference answers change

A single anonymous answer remains the only input at prediction time. MIRA compares it against a bank of answers with public configuration labels. Using answers from the same benchmark helped substantially. A learned comparison did about as well as averaging three text similarities. Applying that same comparison with only the historical examples failed.

## Independent publisher

The [MIT release by alvarobartt](https://huggingface.co/datasets/alvarobartt/hf-mem-traces/blob/0c044ab0f97d609b9a20b6352f0e46f56c302602/runs/release-e4babc0-20261112/results.jsonl) contains 322 controlled attempts, 46 settings on seven shared prompts. Each prompt had one normalized hash. The pinned release identifies requested configurations. Routing, effort and serving versions lack independent confirmation. Older aliases may overlap. No Gemini, ordinary consumer conversations or new verified chat coverage. No sealed evaluations or paid calls.

The [frozen protocol](../research/verification942.md) matched competing references by prompt when fitting 20,662 comparisons on existing training panels. We measured similarity in word, character and formatting patterns. The learned variant also considers function words, length and punctuation. No training prefix matched a valid query. We excluded each query prompt across all settings from its reference bank and removed duplicate prefixes. Empty or filtered attempts count as misses.

| Setting | Candidates | Original | Learned | Simple cosine | Rank combination |
|---|---:|---:|---:|---:|---:|
| Historical examples only |20|17/189|1/189|1/189|19/189|
| Pi examples to Pi |13|8/91|32/91|31/91|16/91|
| Pi examples to Codex and Claude Code |9|9/63|26/63|27/63|14/63|

Compare methods within a row. Thirteen of the 20 target versions occurred in the first row. Five target answers and eight outside answers failed screening. The two reference rows use five or six labeled examples per candidate. No Pi query had six for all candidates. The complete native subset covers only one prompt, with 4/9 for cosine, 3/9 learned and 1/9 original. Its bootstrap intervals are uninformative. Across all seven prompts the descriptive 95% bootstrap interval for the native cosine gain over original is +20.6 to +36.5 percentage points. Reference banks overlap and only seven questions were sampled. This does not establish a deployment gain.

| Native version | Cosine correct of 7 | Learned correct of 7 |
|---|---:|---:|
|Claude Fable 5.2|4|4|
|Claude Haiku 5.5|0|0|
|Claude Opus 5.5|6|6|
|Claude Sonnet 5.5|1|4|
|GPT-6 Astra|6|2|
|GPT-6 Luna|7|2|
|GPT-6 Sol|0|2|
|GPT-6.1 Sol|2|3|
|GPT-6.1 Terra|1|3|

## Rejection

Retrospectively keeping roughly 60% of valid known answers on native clients, cosine kept 37/63, got 20 of those right and accepted 13/21 older GPT answers. Learned kept 37, got 21 right and accepted 11 outsiders. Original kept 37, got 6 right and accepted 12 outsiders. Cosine and learned margin AUROCs were 0.493 and 0.525. On Pi they were 0.561 and 0.459. Keeping all ties increased rank ensemble coverage. These are descriptive thresholds estimated on each scored sample. [Detailed results including all variants and prompt comparisons](verification942.json).

Reproduce with `.venv\Scripts\python.exe -m mira.unified.verify942` in the prepared project with network access to the pinned dataset. AI-assisted implementation, analysis and independent agent review. Only masked top-level answer text goes to the classifier. No raw responses stored. No default changes.
