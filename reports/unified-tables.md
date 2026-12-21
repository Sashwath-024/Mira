# Unified results

Counts are answers, including repeated settings. Do not add overlapping tests. The GPT-only rows do not estimate multi-family accuracy. The last column uses the older ranking at the new number of known answers retained. It is a diagnostic comparison, with no test-based cutoff in the application.

| Source | Known retained | Right among retained | Correct per attempt | Outside passed | Older matched outside |
|---|---:|---:|---:|---:|---:|
| alpaca | 134/300 | 83/134 | 27.7% | 46/200 | 24/200 |
| extra | 328/500 | 318/328 | 63.6% | 20/294 | 205/294 |
| gata | 222/454 | 208/222 | 45.8% | — | — |
| grok-4.7 | 318/1672 | 136/318 | 8.1% | 16/88 | 17/88 |
| julis | 46/300 | 32/46 | 10.7% | 72/100 | 61/100 |
| moonshotai/kimi-k3.1-pro | 318/1672 | 136/318 | 8.1% | 15/88 | 13/88 |
| more_gpt | 330/500 | 317/330 | 63.4% | — | — |
| sensus | 3083/5304 | 2327/3083 | 43.9% | 434/884 | 449/884 |
| share | 483/731 | 460/483 | 62.9% | 35/600 | 412/600 |

Grok was enrolled as an outside example. The two RISE rows use the same known pool. SENSUS tests Qwen, Julis tests DeepSeek, Alpaca pools those two. The supplementary GPT count comes from the corrected full-grid exclusion.

## Twenty candidates on every attempt

The table uses raw choice text in the original research run. See unified-replay.json for the application's canonical JSON check. Dashes mean the source had no examples for that label. Cells show hits divided by attempts.

| Label | Fit | Choice | Science | Forms | Magazines | Minutes |
|---|---:|---:|---:|---:|---:|---:|
| claude-fable-5 | 69 | — | — | 0/10 | 0/10 | 0/9 |
| claude-fable-5-1 | 69 | — | 0/46 | 0/10 | 0/10 | 0/9 |
| claude-fable-5-2 | 150 | 15/24 | 32/92 | 0/10 | — | — |
| claude-haiku-5-5 | 111 | — | 0/92 | 0/10 | 0/10 | 1/9 |
| claude-opus-5 | 69 | — | — | 1/10 | 0/10 | 0/9 |
| claude-opus-5-5 | 261 | 24/24 | 64/92 | 4/10 | 0/10 | 0/9 |
| claude-sonnet-5 | 69 | — | — | 0/10 | 10/10 | 5/9 |
| claude-sonnet-5-5 | 111 | — | 0/92 | 0/10 | 0/10 | 0/9 |
| gemini-4-argon | 111 | — | 0/46 | 0/10 | 0/10 | 0/9 |
| gemini-4-carbon | 64 | — | 0/46 | 0/10 | 0/10 | 0/9 |
| gemini-4-hydrogen | 62 | — | — | 0/10 | 0/10 | 0/9 |
| gemini-4-neon | 205 | 24/24 | 1/46 | 0/10 | 0/10 | 0/9 |
| gpt-6-astra | 69 | — | 0/46 | 0/10 | 0/10 | 1/9 |
| gpt-6-luna | 111 | — | — | 0/10 | 0/10 | 0/9 |
| gpt-6-sol | 69 | — | — | 0/10 | 0/10 | 0/9 |
| gpt-6.1-sol | 111 | — | 0/46 | 0/10 | 0/10 | 0/9 |
| gpt-6.1-terra | 69 | — | 0/46 | 0/10 | 0/10 | 0/9 |
| gpt-6.2-astra | 69 | — | 0/92 | 0/10 | 0/10 | 0/9 |
| gpt-6.2-sol | 69 | — | 0/92 | 0/10 | 0/10 | 0/9 |
| gpt-6.3-astra | 219 | 22/24 | 5/46 | 0/10 | 0/10 | 1/9 |

## Forced version comparisons

| Source | Attempts | Word | Character | Combined | Style challenger |
|---|---:|---:|---:|---:|---:|
| forms | 200 | 10 | 10 | 5 | 10 |
| general_meeting_minutes | 171 | 9 | 8 | 8 | 9 |
| magazine_pages | 190 | 10 | 10 | 10 | 11 |
| prong4 | 96 | 84 | 79 | 85 | 34 |
| science | 920 | 107 | 39 | 102 | 0 |
