# Single-response comparison

Every prediction chose among the same five families. Forced accuracy counts every known attempt, including failures. The main tutoring result averages versions within each family, families within each case, then cases within each problem group. Other tables show pooled counts unless marked balanced. Intervals resample whole groups or prompts.

## Mer · exposed replay

465 attempts · 0 outside the candidate list · 93 groups · 0 unusable slots

Paired gain +18.49 points with 95% interval +10.11 to +26.67.

| Classifier | Right / known | Forced | Equal families | Equal groups and families | Retained | Right among retained |
|---|---:|---:|---:|---:|---:|---:|
| Previous fusion | 61/465 | 13.12% | 16.13% | 16.13% | 93.12% | 12.70% |
| Full-family character | 140/465 | 30.11% | 34.41% | 34.41% | 35.48% | 39.39% |
| Mixed character | 108/465 | 23.23% | 24.64% | 24.64% | 55.91% | 29.62% |
| Mixed word | 205/465 | 44.09% | 46.68% | 46.68% | 38.92% | 71.27% |
| Formatting | 102/465 | 21.94% | 25.00% | 25.00% | 99.35% | 21.86% |
| Updated neural | 119/465 | 25.59% | 27.51% | 27.51% | 96.99% | 25.06% |
| Fusion without neural | 151/465 | 32.47% | 35.57% | 35.57% | 56.34% | 45.80% |
| New fusion | 147/465 | 31.61% | 35.04% | 35.04% | 80.86% | 32.98% |

The table above applies only the score threshold for retention. Below, both filters additionally require a plausible absolute neural likelihood. Lab display also requires over 20 visible characters.

| System and rule | Retained / known | Coverage | Right among retained | Right per attempt | Outside accepted |
|---|---:|---:|---:|---:|---|
| Previous fusion · score | 433/465 | 93.12% | 55/433 (12.70%) | 11.83% | — |
| Previous fusion · both | 140/465 | 30.11% | 12/140 (8.57%) | 2.58% | — |
| Previous fusion · display | 111/465 | 23.87% | 5/111 (4.50%) | 1.08% | — |
| New fusion · score | 376/465 | 80.86% | 124/376 (32.98%) | 26.67% | — |
| New fusion · both | 116/465 | 24.95% | 57/116 (49.14%) | 12.26% | — |
| New fusion · display | 88/465 | 18.92% | 55/88 (62.50%) | 11.83% | — |

| Known family | Previous recall | New recall |
|---|---:|---:|
| claude | 1.08% | 17.92% |
| gpt | 31.18% | 52.15% |

| Diagnostic slice | Known attempts | Previous right | New right |
|---|---:|---:|---:|
| longer | 178 | 9 | 105 |
| overlap | 59 | 14 | 0 |
| short | 287 | 52 | 42 |
| unmatched | 406 | 47 | 147 |

Short means fewer than 20 words. Unmatched means neither the normalized full text nor the neural token sequence appeared in training. Each pair of slices partitions the same known attempts.

## SENSUS · tutoring

6,188 attempts · 884 outside the candidate list · 343 groups · 17 unusable slots

Paired gain +7.74 points with 95% interval +5.92 to +9.57.

| Classifier | Right / known | Forced | Equal families | Equal groups and families | Retained | Right among retained |
|---|---:|---:|---:|---:|---:|---:|
| Previous fusion | 2135/5304 | 40.25% | 36.51% | 36.44% | 68.08% | 42.92% |
| Full-family character | 2764/5304 | 52.11% | 37.29% | 37.29% | 90.37% | 55.56% |
| Mixed character | 2962/5304 | 55.84% | 45.19% | 45.07% | 75.09% | 65.85% |
| Mixed word | 3043/5304 | 57.37% | 48.03% | 47.81% | 87.84% | 61.88% |
| Formatting | 2622/5304 | 49.43% | 33.68% | 33.60% | 99.57% | 49.61% |
| Updated neural | 1916/5304 | 36.12% | 29.94% | 29.91% | 71.68% | 41.08% |
| Fusion without neural | 2957/5304 | 55.75% | 44.63% | 44.38% | 81.71% | 63.27% |
| New fusion | 2998/5304 | 56.52% | 44.34% | 44.19% | 75.49% | 68.01% |

The table above applies only the score threshold for retention. Below, both filters additionally require a plausible absolute neural likelihood. Lab display also requires over 20 visible characters.

| System and rule | Retained / known | Coverage | Right among retained | Right per attempt | Outside accepted |
|---|---:|---:|---:|---:|---|
| Previous fusion · score | 3611/5304 | 68.08% | 1550/3611 (42.92%) | 29.22% | qwen 491/884 |
| Previous fusion · both | 3454/5304 | 65.12% | 1508/3454 (43.66%) | 28.43% | qwen 491/884 |
| Previous fusion · display | 3454/5304 | 65.12% | 1508/3454 (43.66%) | 28.43% | qwen 491/884 |
| New fusion · score | 4004/5304 | 75.49% | 2723/4004 (68.01%) | 51.34% | qwen 672/884 |
| New fusion · both | 3835/5304 | 72.30% | 2597/3835 (67.72%) | 48.96% | qwen 672/884 |
| New fusion · display | 3835/5304 | 72.30% | 2597/3835 (67.72%) | 48.96% | qwen 672/884 |

| Known family | Previous recall | New recall |
|---|---:|---:|
| claude | 43.16% | 23.53% |
| gemini | 21.95% | 18.21% |
| gpt | 44.42% | 91.29% |

| Diagnostic slice | Known attempts | Previous right | New right |
|---|---:|---:|---:|
| longer | 5276 | 2133 | 2990 |
| short | 28 | 2 | 8 |
| unmatched | 5304 | 2135 | 2998 |

Short means fewer than 20 words. Unmatched means neither the normalized full text nor the neural token sequence appeared in training. Each pair of slices partitions the same known attempts.

## Julis · Slovak

400 attempts · 100 outside the candidate list · 100 groups · 0 unusable slots

| Classifier | Right / known | Forced | Equal families | Equal groups and families | Retained | Right among retained |
|---|---:|---:|---:|---:|---:|---:|
| Previous fusion | 14/300 | 4.67% | 4.67% | 4.67% | 78.00% | 3.42% |
| Full-family character | 151/300 | 50.33% | 50.33% | 50.33% | 69.67% | 47.85% |
| Mixed character | 138/300 | 46.00% | 46.00% | 46.00% | 74.67% | 52.23% |
| Mixed word | 171/300 | 57.00% | 57.00% | 57.00% | 63.00% | 70.37% |
| Formatting | 119/300 | 39.67% | 39.67% | 39.67% | 98.67% | 40.20% |
| Updated neural | 49/300 | 16.33% | 16.33% | 16.33% | 66.00% | 15.15% |
| Fusion without neural | 154/300 | 51.33% | 51.33% | 51.33% | 69.67% | 60.77% |
| New fusion | 152/300 | 50.67% | 50.67% | 50.67% | 59.67% | 68.16% |

The table above applies only the score threshold for retention. Below, both filters additionally require a plausible absolute neural likelihood. Lab display also requires over 20 visible characters.

| System and rule | Retained / known | Coverage | Right among retained | Right per attempt | Outside accepted |
|---|---:|---:|---:|---:|---|
| Previous fusion · score | 234/300 | 78.00% | 8/234 (3.42%) | 2.67% | deepseek 74/100 |
| Previous fusion · both | 129/300 | 43.00% | 7/129 (5.43%) | 2.33% | deepseek 43/100 |
| Previous fusion · display | 129/300 | 43.00% | 7/129 (5.43%) | 2.33% | deepseek 43/100 |
| New fusion · score | 179/300 | 59.67% | 122/179 (68.16%) | 40.67% | deepseek 89/100 |
| New fusion · both | 104/300 | 34.67% | 75/104 (72.12%) | 25.00% | deepseek 54/100 |
| New fusion · display | 104/300 | 34.67% | 75/104 (72.12%) | 25.00% | deepseek 54/100 |

| Known family | Previous recall | New recall |
|---|---:|---:|
| claude | 2.00% | 22.00% |
| gemini | 2.00% | 88.00% |
| gpt | 10.00% | 42.00% |

| Diagnostic slice | Known attempts | Previous right | New right |
|---|---:|---:|---:|
| longer | 292 | 13 | 149 |
| short | 8 | 1 | 3 |
| unmatched | 300 | 14 | 152 |

Short means fewer than 20 words. Unmatched means neither the normalized full text nor the neural token sequence appeared in training. Each pair of slices partitions the same known attempts.

## Polyarti · memory

400 attempts · 0 outside the candidate list · 10 groups · 0 unusable slots

| Classifier | Right / known | Forced | Equal families | Equal groups and families | Retained | Right among retained |
|---|---:|---:|---:|---:|---:|---:|
| Previous fusion | 126/400 | 31.50% | 31.50% | 31.61% | 98.00% | 31.63% |
| Full-family character | 22/400 | 5.50% | 5.50% | 5.37% | 33.25% | 6.77% |
| Mixed character | 6/400 | 1.50% | 1.50% | 1.78% | 93.00% | 1.08% |
| Mixed word | 55/400 | 13.75% | 13.75% | 13.83% | 67.25% | 7.81% |
| Formatting | 22/400 | 5.50% | 5.50% | 5.63% | 99.75% | 5.51% |
| Updated neural | 130/400 | 32.50% | 32.50% | 33.16% | 99.50% | 32.66% |
| Fusion without neural | 12/400 | 3.00% | 3.00% | 3.43% | 89.00% | 2.81% |
| New fusion | 127/400 | 31.75% | 31.75% | 32.37% | 94.25% | 32.10% |

The table above applies only the score threshold for retention. Below, both filters additionally require a plausible absolute neural likelihood. Lab display also requires over 20 visible characters.

| System and rule | Retained / known | Coverage | Right among retained | Right per attempt | Outside accepted |
|---|---:|---:|---:|---:|---|
| Previous fusion · score | 392/400 | 98.00% | 124/392 (31.63%) | 31.00% | — |
| Previous fusion · both | 68/400 | 17.00% | 21/68 (30.88%) | 5.25% | — |
| Previous fusion · display | 22/400 | 5.50% | 2/22 (9.09%) | 0.50% | — |
| New fusion · score | 377/400 | 94.25% | 121/377 (32.10%) | 30.25% | — |
| New fusion · both | 62/400 | 15.50% | 8/62 (12.90%) | 2.00% | — |
| New fusion · display | 17/400 | 4.25% | 2/17 (11.76%) | 0.50% | — |

| Known family | Previous recall | New recall |
|---|---:|---:|
| claude | 0.00% | 44.50% |
| gpt | 63.00% | 19.00% |

| Diagnostic slice | Known attempts | Previous right | New right |
|---|---:|---:|---:|
| longer | 6 | 0 | 0 |
| overlap | 16 | 4 | 4 |
| short | 394 | 126 | 127 |
| unmatched | 384 | 122 | 123 |

Short means fewer than 20 words. Unmatched means neither the normalized full text nor the neural token sequence appeared in training. Each pair of slices partitions the same known attempts.

## AlpacaEval · held-out instructions

700 attempts · 200 outside the candidate list · 100 groups · 0 unusable slots

| Classifier | Right / known | Forced | Equal families | Equal groups and families | Retained | Right among retained |
|---|---:|---:|---:|---:|---:|---:|
| Previous fusion | 111/500 | 22.20% | 22.20% | 22.20% | 61.40% | 22.48% |
| Full-family character | 325/500 | 65.00% | 65.00% | 65.00% | 83.80% | 71.12% |
| Mixed character | 307/500 | 61.40% | 61.40% | 61.40% | 84.40% | 66.59% |
| Mixed word | 300/500 | 60.00% | 60.00% | 60.00% | 81.80% | 65.53% |
| Formatting | 271/500 | 54.20% | 54.20% | 54.20% | 99.40% | 54.53% |
| Updated neural | 220/500 | 44.00% | 44.00% | 44.00% | 71.00% | 47.04% |
| Fusion without neural | 320/500 | 64.00% | 64.00% | 64.00% | 81.40% | 69.53% |
| New fusion | 327/500 | 65.40% | 65.40% | 65.40% | 78.20% | 71.87% |

The table above applies only the score threshold for retention. Below, both filters additionally require a plausible absolute neural likelihood. Lab display also requires over 20 visible characters.

| System and rule | Retained / known | Coverage | Right among retained | Right per attempt | Outside accepted |
|---|---:|---:|---:|---:|---|
| Previous fusion · score | 307/500 | 61.40% | 69/307 (22.48%) | 13.80% | deepseek 68/100, qwen 70/100 |
| Previous fusion · both | 281/500 | 56.20% | 66/281 (23.49%) | 13.20% | deepseek 65/100, qwen 65/100 |
| Previous fusion · display | 279/500 | 55.80% | 65/279 (23.30%) | 13.00% | deepseek 65/100, qwen 64/100 |
| New fusion · score | 391/500 | 78.20% | 281/391 (71.87%) | 56.20% | deepseek 68/100, qwen 68/100 |
| New fusion · both | 369/500 | 73.80% | 273/369 (73.98%) | 54.60% | deepseek 67/100, qwen 65/100 |
| New fusion · display | 367/500 | 73.40% | 272/367 (74.11%) | 54.40% | deepseek 67/100, qwen 64/100 |

| Known family | Previous recall | New recall |
|---|---:|---:|
| claude | 1.00% | 80.00% |
| gemini | 20.00% | 63.00% |
| gpt | 20.00% | 54.00% |
| llama | 16.00% | 70.00% |
| mistral | 54.00% | 60.00% |

| Diagnostic slice | Known attempts | Previous right | New right |
|---|---:|---:|---:|
| longer | 462 | 106 | 313 |
| overlap | 1 | 0 | 1 |
| short | 38 | 5 | 14 |
| unmatched | 499 | 111 | 326 |

Short means fewer than 20 words. Unmatched means neither the normalized full text nor the neural token sequence appeared in training. Each pair of slices partitions the same known attempts.

## MAABench · exposed new-task replay

1,500 attempts · 0 outside the candidate list · 300 groups · 0 unusable slots

| Classifier | Right / known | Forced | Equal families | Equal groups and families | Retained | Right among retained |
|---|---:|---:|---:|---:|---:|---:|
| Previous fusion | 1184/1500 | 78.93% | 78.93% | 78.93% | 81.40% | 85.01% |
| Full-family character | 1096/1500 | 73.07% | 73.07% | 73.07% | 84.07% | 79.14% |
| Mixed character | 1016/1500 | 67.73% | 67.73% | 67.73% | 88.13% | 71.63% |
| Mixed word | 990/1500 | 66.00% | 66.00% | 66.00% | 90.33% | 68.78% |
| Formatting | 751/1500 | 50.07% | 50.07% | 50.07% | 94.40% | 50.85% |
| Updated neural | 1108/1500 | 73.87% | 73.87% | 73.87% | 91.47% | 75.87% |
| Fusion without neural | 1012/1500 | 67.47% | 67.47% | 67.47% | 87.73% | 71.58% |
| New fusion | 1093/1500 | 72.87% | 72.87% | 72.87% | 86.80% | 77.19% |

The table above applies only the score threshold for retention. Below, both filters additionally require a plausible absolute neural likelihood. Lab display also requires over 20 visible characters.

| System and rule | Retained / known | Coverage | Right among retained | Right per attempt | Outside accepted |
|---|---:|---:|---:|---:|---|
| Previous fusion · score | 1221/1500 | 81.40% | 1038/1221 (85.01%) | 69.20% | — |
| Previous fusion · both | 1096/1500 | 73.07% | 913/1096 (83.30%) | 60.87% | — |
| Previous fusion · display | 1096/1500 | 73.07% | 913/1096 (83.30%) | 60.87% | — |
| New fusion · score | 1302/1500 | 86.80% | 1005/1302 (77.19%) | 67.00% | — |
| New fusion · both | 1137/1500 | 75.80% | 840/1137 (73.88%) | 56.00% | — |
| New fusion · display | 1137/1500 | 75.80% | 840/1137 (73.88%) | 56.00% | — |

| Known family | Previous recall | New recall |
|---|---:|---:|
| claude | 97.67% | 99.67% |
| gemini | 78.00% | 63.67% |
| gpt | 99.67% | 100.00% |
| llama | 63.67% | 45.33% |
| mistral | 55.67% | 55.67% |

| Diagnostic slice | Known attempts | Previous right | New right |
|---|---:|---:|---:|
| longer | 1500 | 1184 | 1093 |
| unmatched | 1500 | 1184 | 1093 |

Short means fewer than 20 words. Unmatched means neither the normalized full text nor the neural token sequence appeared in training. Each pair of slices partitions the same known attempts.
