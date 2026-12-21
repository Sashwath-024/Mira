# Frontier results by task

Each row uses a single response. Experiments with overlapping subsets must never be summed. All closed scores count unusable attempts as failures. The scientific complete-case row is the predeclared paired comparison.

## Exact release, forced choice

All model columns show correct counts. Scratch averages probabilities across three seeds. The ensemble gives one vote each in probability space to word, character and scratch models.

| Fit | Test | Attempts | Word | Character | Scratch | Ensemble |
|---|---|---:|---:|---:|---:|---:|
| ctx | ctx | 54 | 31 | 32 | 19 | 32 |
| ed | ed | 54 | 17 | 19 | 11 | 15 |
| en | en | 18 | 6 | 8 | 7 | 6 |
| four | dec | 28 | 11 | 11 | 11 | 12 |
| four | forms | 40 | 10 | 13 | 12 | 11 |
| four | prong4 | 96 | 86 | 88 | 87 | 90 |
| four | science | 184 | 86 | 118 | 82 | 101 |
| four | science, complete | 96 | 52 | 75 | 47 | 63 |
| lit | lit | 72 | 26 | 32 | 27 | 30 |
| nf | nf | 54 | 25 | 22 | 19 | 23 |
| prong1 | prong1 | 216 | 196 | 200 | 187 | 201 |
| prong2 | prong2 | 224 | 150 | 169 | 163 | 163 |
| prong3 | prong3 | 160 | 44 | 47 | 50 | 47 |
| six | forms | 60 | 10 | 10 | 11 | 10 |

## Family check

Prior and new are forced three-family macro recalls. Prior uses the previous lab's ranking restricted to the three families. The conservative display applies agreement and calibration. Its accuracy counts only accepted known replies. The last two columns compare false accepts on outside families at the same known count, with possible ties. The reference is a diagnostic cutoff chosen on each test. A dash means the comparison has no denominator.

| Source | Prior | New | Known coverage | Correct among retained | Outside accepted | Prior at matched count |
|---|---:|---:|---:|---:|---:|---:|
| alpaca | 62.7% | 59.7% | 21/300 | 21/21 | 9/400 | 5/400 |
| chatglm2-6b | 62.7% | 59.7% | 21/300 | 21/21 | 0/100 | 1/100 |
| dec | 35.7% | 44.0% | 1/70 | 1/1 | — | — |
| domain | 81.2% | 81.2% | 174/900 | 166/174 | 9/600 | 0/600 |
| essay | 20.3% | 26.9% | 26/1440 | 25/26 | 191/1560 | 242/1560 |
| forms | 22.9% | 35.0% | 0/200 | — | — | — |
| julis | 64.7% | 70.0% | 5/300 | 5/5 | 9/100 | 35/100 |
| memory | 43.8% | 50.2% | 9/400 | 8/9 | — | — |
| mer | 59.1% | 57.7% | 20/465 | 15/20 | — | — |
| phi-2 | 62.7% | 59.7% | 21/300 | 21/21 | 0/100 | 0/100 |
| plain | 84.0% | 71.4% | 106/731 | 101/106 | 167/600 | 265/600 |
| prong4 | 38.2% | 67.4% | 0/96 | — | — | — |
| reddgr | 45.3% | 47.8% | 16/600 | 8/16 | — | — |
| science | 30.6% | 43.6% | 89/920 | 45/89 | — | — |
| sensus | 41.9% | 74.6% | 983/5304 | 981/983 | 45/884 | 42/884 |
| share | 87.8% | 78.8% | 157/731 | 153/157 | 131/600 | 255/600 |
| write | 35.7% | 44.0% | 1/70 | 1/1 | 0/42 | 0/42 |

## Version coverage in the three-family test

These counts measure correct family assignments by reported release before abstention. Science includes all recorded reasoning settings. Repeated efforts share questions. Only ten high-effort form cases per label are available. Older labels may be aliases.

| Reported version | Forms | Science | Tutoring replay | Exact training panel |
|---|---:|---:|---:|---|
| claude-fable-5 | 10/10 | — | — | — |
| claude-fable-5-1 | 10/10 | 17/46 | — | — |
| claude-fable-5-2 | 10/10 | 36/92 | 781/884 | four |
| claude-haiku-5-5 | 10/10 | 72/92 | — | six |
| claude-opus-5 | 7/10 | — | — | — |
| claude-opus-5-5 | 9/10 | 31/92 | 767/884 | four, six |
| claude-sonnet-5 | 10/10 | — | — | — |
| claude-sonnet-5-5 | 10/10 | 34/92 | — | six |
| gemini-4-argon | 0/10 | 8/46 | — | six |
| gemini-4-carbon | 0/10 | 3/46 | 365/884 | — |
| gemini-4-hydrogen | 0/10 | — | — | — |
| gemini-4-neon | 0/10 | 7/46 | — | four |
| gpt-6-astra | 0/10 | 35/46 | — | — |
| gpt-6-luna | 6/10 | — | — | six |
| gpt-6-sol | 1/10 | — | — | — |
| gpt-6.1-sol | 0/10 | 33/46 | 801/884 | six |
| gpt-6.1-terra | 1/10 | 40/46 | — | — |
| gpt-6.2-astra | 0/10 | 60/92 | 858/884 | — |
| gpt-6.2-sol | 0/10 | 72/92 | 858/884 | — |
| gpt-6.3-astra | 0/10 | 25/46 | — | four |

## Outside families

Known negatives are Mistral, Llama and the calibration Gemma settings. Kimi uses writing prompts seen in fitting. The December positives for that row come from a different collection round. The essay comparison uses only Claude as known. Grok and the historical tasks are exposed replays.

| Test | Outside | Accepted | Matched prior |
|---|---|---:|---:|
| alpaca | DeepSeek | 3/100 | 0/100 |
| alpaca | Llama | 0/100 | 1/100 |
| alpaca | Mistral | 0/100 | 0/100 |
| alpaca | Qwen | 6/100 | 4/100 |
| chatglm2-6b | chatglm2-6b | 0/100 | 1/100 |
| domain | Llama | 5/300 | 0/300 |
| domain | Mistral | 4/300 | 0/300 |
| essay | deepseek-r1:1.5b | 6/120 | 5/120 |
| essay | gemma3:1b | 16/120 | 11/120 |
| essay | gemma3:4b | 17/120 | 11/120 |
| essay | gemma4:e2b-it-qat | 2/120 | 3/120 |
| essay | granite4.1:3b | 25/120 | 29/120 |
| essay | ministral-3:3b | 26/120 | 83/120 |
| essay | nemotron-3-nano:4b | 34/120 | 31/120 |
| essay | phi4-mini | 22/120 | 0/120 |
| essay | qwen3.5:4b | 5/120 | 2/120 |
| essay | qwen3:0.6b | 6/120 | 4/120 |
| essay | qwen3:1.7b | 16/120 | 28/120 |
| essay | qwen3:4b-instruct | 16/120 | 35/120 |
| essay | smollm2:1.7b | 0/120 | 0/120 |
| julis | DeepSeek | 9/100 | 35/100 |
| phi-2 | phi-2 | 0/100 | 0/100 |
| plain | Grok | 167/600 | 265/600 |
| sensus | Qwen | 45/884 | 42/884 |
| share | Grok | 131/600 | 255/600 |
| write | moonshotai/kimi-k3 | 0/42 | 0/42 |
