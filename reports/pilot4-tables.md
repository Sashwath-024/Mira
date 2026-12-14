# Pilot 4 | Measurement tables

All accuracies are percentages. Top-1 always uses eight labels unless marked as a restricted comparison. Blank support is shown as an em dash. [Study](pilot4.md) · [Complete metrics](pilot4.json) · [CSV](pilot4-curves.csv)

## Primary fusion, all attempted episodes

| Slots | Order | Exact | Panel 95% | F1 | NLL | Brier | ECE | Attempts | Valid | Tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | random | 25.7 | 24.1–27.4 | 22.2 | 1.895 | 0.822 | 0.014 | 1.03 | 0.98 | 86 |
| 1 | fixed | 32.8 | 27.3–38.3 | 28.7 | 1.787 | 0.782 | 0.065 | 1.10 | 0.93 | 128 |
| 1 | targeted | 32.8 | 27.3–38.3 | 28.7 | 1.787 | 0.782 | 0.065 | 1.10 | 0.93 | 128 |
| 2 | random | 30.6 | 28.8–32.2 | 28.2 | 1.779 | 0.783 | 0.021 | 2.06 | 1.96 | 185 |
| 2 | fixed | 35.2 | 28.1–43.0 | 32.7 | 1.761 | 0.771 | 0.094 | 2.27 | 1.80 | 300 |
| 2 | targeted | 35.2 | 28.1–43.0 | 32.7 | 1.761 | 0.771 | 0.094 | 2.27 | 1.80 | 300 |
| 4 | random | 40.5 | 38.9–42.1 | 39.1 | 1.534 | 0.699 | 0.032 | 4.11 | 3.93 | 369 |
| 4 | fixed | 43.0 | 32.8–52.3 | 40.2 | 1.488 | 0.686 | 0.112 | 4.28 | 3.79 | 440 |
| 4 | targeted | 47.7 | 38.3–57.0 | 45.3 | 1.386 | 0.637 | 0.081 | 4.27 | 3.80 | 427 |
| 8 | random | 52.7 | 49.6–55.7 | 51.9 | 1.222 | 0.582 | 0.027 | 8.22 | 7.86 | 730 |
| 8 | fixed | 65.6 | 59.4–71.9 | 63.7 | 1.072 | 0.485 | 0.101 | 8.34 | 7.74 | 751 |
| 8 | targeted | 62.5 | 56.2–69.5 | 60.9 | 0.974 | 0.463 | 0.050 | 8.33 | 7.74 | 777 |
| 16 | random | 68.4 | 64.7–71.8 | 68.1 | 0.823 | 0.418 | 0.025 | 16.42 | 15.72 | 1441 |
| 16 | fixed | 78.9 | 74.2–83.6 | 78.9 | 0.821 | 0.344 | 0.075 | 16.45 | 15.66 | 1464 |
| 16 | targeted | 78.9 | 73.4–85.2 | 78.4 | 0.739 | 0.325 | 0.043 | 16.47 | 15.62 | 1474 |
| 24 | random | 77.3 | 73.1–81.2 | 77.1 | 0.602 | 0.308 | 0.017 | 24.64 | 23.57 | 2165 |
| 24 | fixed | 77.3 | 72.7–81.2 | 76.7 | 0.607 | 0.289 | 0.060 | 24.77 | 23.48 | 2190 |
| 24 | targeted | 84.4 | 79.7–89.1 | 84.1 | 0.499 | 0.252 | 0.040 | 24.70 | 23.49 | 2224 |
| 32 | random | 85.2 | 79.7–89.8 | 85.1 | 0.480 | 0.233 | 0.063 | 32.82 | 31.44 | 2874 |
| 32 | fixed | 85.2 | 79.7–89.8 | 85.1 | 0.480 | 0.233 | 0.063 | 32.82 | 31.44 | 2874 |
| 32 | targeted | 85.2 | 79.7–89.8 | 85.1 | 0.480 | 0.233 | 0.063 | 32.82 | 31.44 | 2874 |

## Architectures and controls under a shared random schedule

| Method | 1 | 2 | 4 | 8 | 16 | 24 | 32 | 32-call F1 | 32-call ECE |
|---|---|---|---|---|---|---|---|---|---|
| raw | 25.5 | 29.4 | 39.1 | 51.2 | 66.9 | 76.2 | 85.2 | 85.1 | 0.058 |
| format | 25.1 | 29.0 | 38.6 | 49.0 | 62.0 | 70.6 | 73.4 | 73.4 | 0.104 |
| normalized | 22.8 | 26.2 | 35.9 | 47.2 | 60.0 | 69.3 | 74.2 | 73.8 | 0.113 |
| collapsed | 24.8 | 29.4 | 38.4 | 49.2 | 61.6 | 69.7 | 72.7 | 72.6 | 0.072 |
| punctuation | 20.0 | 23.3 | 29.8 | 40.4 | 51.5 | 58.2 | 62.5 | 62.0 | 0.093 |
| length | 20.7 | 21.8 | 22.2 | 24.5 | 30.1 | 33.8 | 37.5 | 32.5 | 0.098 |
| behaviour | 23.4 | 25.3 | 33.9 | 41.3 | 54.6 | 61.8 | 69.5 | 69.6 | 0.114 |
| encoder | 25.2 | 30.7 | 37.7 | 46.1 | 57.3 | 63.0 | 65.6 | 64.8 | 0.082 |
| joint | 29.3 | 33.5 | 45.5 | 58.9 | 72.3 | 81.2 | 85.2 | 85.4 | 0.057 |
| cnn17 | 25.3 | 30.2 | 37.4 | 46.6 | 56.1 | 61.8 | 63.3 | 61.5 | 0.059 |
| mlp17 | 27.3 | 33.0 | 41.0 | 52.7 | 62.6 | 67.1 | 67.2 | 66.4 | 0.138 |
| cnn43 | 25.5 | 30.3 | 37.0 | 46.3 | 57.2 | 63.5 | 68.8 | 68.9 | 0.077 |
| mlp43 | 27.5 | 33.6 | 43.3 | 55.7 | 68.1 | 74.4 | 77.3 | 76.6 | 0.081 |
| cnn91 | 27.5 | 30.9 | 37.6 | 47.2 | 57.7 | 64.3 | 68.0 | 67.2 | 0.045 |
| mlp91 | 28.6 | 34.8 | 42.2 | 52.7 | 63.6 | 68.9 | 71.1 | 70.7 | 0.087 |
| cnn | 27.3 | 31.2 | 39.9 | 50.2 | 61.5 | 68.8 | 72.7 | 71.8 | 0.068 |
| mlp | 28.3 | 33.9 | 43.4 | 56.0 | 68.2 | 75.9 | 77.3 | 76.7 | 0.112 |
| fusion | 25.7 | 30.6 | 40.5 | 52.7 | 68.4 | 77.3 | 85.2 | 85.1 | 0.063 |
| ensemble | 29.1 | 35.4 | 46.6 | 60.3 | 74.5 | 82.9 | 86.7 | 86.5 | 0.022 |

## Pair-specific accuracy

Each row uses 32 episodes. Swaps are predictions of the paired sibling among all eight. Restricted accuracy reranks the same scores with two labels. Pair membership is supplied only for that diagnostic.

### Qwen500 and Coder500

| Order | 1 | 2 | 4 | 8 | 16 | 24 | 32 | 32 swaps | 32 restricted |
|---|---|---|---|---|---|---|---|---|---|
| random | 5.3 | 14.1 | 26.7 | 44.7 | 63.9 | 71.4 | 78.1 | 3.1 | 96.9 |
| fixed | 12.5 | 18.8 | 37.5 | 59.4 | 65.6 | 68.8 | 78.1 | 3.1 | 96.9 |
| targeted | 12.5 | 18.8 | 53.1 | 50.0 | 71.9 | 81.2 | 78.1 | 3.1 | 96.9 |

### Qwen1500 and Coder1500

| Order | 1 | 2 | 4 | 8 | 16 | 24 | 32 | 32 swaps | 32 restricted |
|---|---|---|---|---|---|---|---|---|---|
| random | 13.8 | 15.6 | 22.7 | 32.7 | 47.7 | 58.9 | 68.8 | 6.2 | 84.4 |
| fixed | 12.5 | 15.6 | 9.4 | 40.6 | 65.6 | 62.5 | 68.8 | 6.2 | 84.4 |
| targeted | 12.5 | 15.6 | 9.4 | 34.4 | 68.8 | 65.6 | 68.8 | 6.2 | 84.4 |

### LFM350 and LFM700

| Order | 1 | 2 | 4 | 8 | 16 | 24 | 32 | 32 swaps | 32 restricted |
|---|---|---|---|---|---|---|---|---|---|
| random | 28.7 | 34.8 | 49.5 | 61.4 | 78.1 | 87.5 | 96.9 | 0.0 | 100.0 |
| fixed | 46.9 | 59.4 | 59.4 | 71.9 | 90.6 | 84.4 | 96.9 | 0.0 | 100.0 |
| targeted | 46.9 | 59.4 | 56.2 | 68.8 | 78.1 | 93.8 | 96.9 | 0.0 | 100.0 |

### Qwen500 and Qwen1500

| Order | 1 | 2 | 4 | 8 | 16 | 24 | 32 | 32 swaps | 32 restricted |
|---|---|---|---|---|---|---|---|---|---|
| random | 1.4 | 5.8 | 15.6 | 28.1 | 44.1 | 51.1 | 59.4 | 3.1 | 84.4 |
| fixed | 3.1 | 6.2 | 15.6 | 31.2 | 53.1 | 46.9 | 59.4 | 3.1 | 84.4 |
| targeted | 3.1 | 6.2 | 25.0 | 25.0 | 53.1 | 62.5 | 59.4 | 3.1 | 84.4 |

### Coder500 and Coder1500

| Order | 1 | 2 | 4 | 8 | 16 | 24 | 32 | 32 swaps | 32 restricted |
|---|---|---|---|---|---|---|---|---|---|
| random | 17.7 | 23.9 | 33.8 | 49.2 | 67.5 | 79.2 | 87.5 | 0.0 | 96.9 |
| fixed | 21.9 | 28.1 | 31.2 | 68.8 | 78.1 | 84.4 | 87.5 | 0.0 | 96.9 |
| targeted | 21.9 | 28.1 | 37.5 | 59.4 | 87.5 | 84.4 | 87.5 | 0.0 | 96.9 |

## Development utility and held outcomes

Four development choices are in fold order. The held accuracy uses one A+B draw averaged across both draws. No held score determined these choices.

| Pair | Fold 0 | Fold 1 | Fold 2 | Fold 3 |
|---|---|---|---|---|
| Qwen500 vs Coder500 | edge | edge | difficulty | edge |
| Qwen1500 vs Coder1500 | difficulty | edge | difficulty | edge |
| LFM350 vs LFM700 | edge | edge | edge | edge |
| Qwen500 vs Qwen1500 | structure | edge | edge | edge |
| Coder500 vs Coder1500 | code | edge | difficulty | edge |

| Category | All | Small Qwen | Larger Qwen | LFM | Format after omission | Fusion after omission |
|---|---|---|---|---|---|---|
| code | 24.6 | 9.4 | 18.8 | 37.5 | 69.5 | 75.8 |
| algorithm | 24.2 | 0.0 | 12.5 | 15.6 | 71.1 | 84.4 |
| edge | 37.5 | 32.8 | 17.2 | 48.4 | 67.2 | 74.2 |
| difficulty | 31.6 | 9.4 | 7.8 | 56.2 | 70.3 | 79.7 |
| priority | 28.1 | 23.4 | 10.9 | 4.7 | 72.7 | 85.2 |
| structure | 35.2 | 23.4 | 20.3 | 34.4 | 64.8 | 70.3 |
| consistency | 28.9 | 12.5 | 15.6 | 29.7 | 75.0 | 82.8 |
| review | 28.9 | 3.1 | 10.9 | 50.0 | 75.0 | 83.6 |

Omission removes the four answers of the indicated category at inference, leaving 28 slots. The classifier is unchanged.

## Collection quality and self-review

Valid counts by condition. Review columns count valid paired attempts meeting both key and format before and after review. Both directions matter.

| Label | Native of 512 | Shift of 128 | Plain of 32 | CPU of 8 | Review pairs | Repairs | Regressions |
|---|---|---|---|---|---|---|---|
| Smol360 | 508 | 126 | 24 | 8 | 32 | 0 | 1 |
| Qwen500 | 509 | 127 | 11 | 8 | 32 | 1 | 2 |
| Coder500 | 502 | 128 | 31 | 8 | 32 | 0 | 1 |
| LFM350 | 486 | 128 | 24 | 8 | 29 | 1 | 0 |
| LFM700 | 490 | 128 | 9 | 8 | 29 | 0 | 5 |
| Qwen1500 | 509 | 128 | 28 | 8 | 32 | 6 | 2 |
| Coder1500 | 510 | 127 | 17 | 8 | 32 | 0 | 4 |
| Granite2B | 510 | 128 | 12 | 8 | 32 | 2 | 2 |

## Environment transfer

Compare eight first-arm slots per episode. Full scores retain invalid slots as zero evidence. Matched columns use jointly valid answers and exclude empty episodes. Common columns also require all eight sources to complete a prompt in both conditions, dropping empty panels. Comparison populations differ. Environmental probability metrics in JSON use unscaled logits.

### repeat · 993 of 1024 jointly valid responses · 105 shared tasks · 0 empty matched episodes

| Method | Native | Other | Matched native | Matched other | Common native | Common other |
|---|---|---|---|---|---|---|
| raw | 64.8 | 51.6 | 63.3 | 50.0 | 50.0 | 43.8 |
| format | 56.2 | 55.5 | 53.1 | 51.6 | 46.9 | 46.9 |
| normalized | 54.7 | 43.0 | 51.6 | 43.0 | 43.0 | 39.8 |
| behaviour | 46.9 | 53.9 | 46.1 | 54.7 | 44.5 | 47.7 |
| encoder | 49.2 | 46.9 | 47.7 | 44.5 | 44.5 | 46.1 |
| joint | 63.3 | 64.1 | 61.7 | 60.9 | 51.6 | 53.9 |
| cnn | 59.4 | 54.7 | 58.6 | 55.5 | 55.5 | 47.7 |
| fusion | 61.7 | 60.9 | 58.6 | 57.8 | 51.6 | 50.8 |

### shift · 1001 of 1024 jointly valid responses · 112 shared tasks · 0 empty matched episodes

| Method | Native | Other | Matched native | Matched other | Common native | Common other |
|---|---|---|---|---|---|---|
| raw | 64.8 | 20.3 | 64.8 | 21.9 | 56.2 | 22.7 |
| format | 56.2 | 22.7 | 56.2 | 21.9 | 53.1 | 15.6 |
| normalized | 54.7 | 14.1 | 54.7 | 13.3 | 47.7 | 14.1 |
| behaviour | 46.9 | 29.7 | 46.9 | 30.5 | 46.9 | 28.9 |
| encoder | 49.2 | 25.0 | 49.2 | 25.8 | 51.6 | 25.8 |
| joint | 63.3 | 34.4 | 63.3 | 33.6 | 59.4 | 29.7 |
| cnn | 59.4 | 27.3 | 59.4 | 26.6 | 56.2 | 24.2 |
| fusion | 61.7 | 23.4 | 61.7 | 23.4 | 57.0 | 23.4 |

### plain · 154 of 256 jointly valid responses · 1 shared tasks · 0 empty matched episodes

| Method | Native | Other | Matched native | Matched other | Common native | Common other |
|---|---|---|---|---|---|---|
| raw | 46.9 | 21.9 | 34.4 | 21.9 | 25.0 | 25.0 |
| format | 46.9 | 21.9 | 34.4 | 21.9 | 25.0 | 37.5 |
| normalized | 40.6 | 21.9 | 34.4 | 21.9 | 12.5 | 25.0 |
| behaviour | 43.8 | 12.5 | 37.5 | 12.5 | 37.5 | 25.0 |
| encoder | 43.8 | 31.2 | 34.4 | 31.2 | 37.5 | 25.0 |
| joint | 53.1 | 25.0 | 43.8 | 25.0 | 37.5 | 37.5 |
| cnn | 50.0 | 21.9 | 43.8 | 21.9 | 37.5 | 37.5 |
| fusion | 40.6 | 21.9 | 34.4 | 21.9 | 25.0 | 37.5 |

### cpu · 64 of 64 jointly valid responses · 8 shared tasks · 0 empty matched episodes

| Method | Native | Other | Matched native | Matched other | Common native | Common other |
|---|---|---|---|---|---|---|
| raw | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| format | 62.5 | 50.0 | 62.5 | 50.0 | 62.5 | 50.0 |
| normalized | 62.5 | 62.5 | 62.5 | 62.5 | 62.5 | 62.5 |
| behaviour | 50.0 | 37.5 | 50.0 | 37.5 | 50.0 | 37.5 |
| encoder | 50.0 | 37.5 | 50.0 | 37.5 | 50.0 | 37.5 |
| joint | 75.0 | 50.0 | 75.0 | 50.0 | 75.0 | 50.0 |
| cnn | 62.5 | 50.0 | 62.5 | 50.0 | 62.5 | 50.0 |
| fusion | 37.5 | 62.5 | 37.5 | 62.5 | 37.5 | 62.5 |

## Selective decisions and hard caps

| Policy | Coverage | Accuracy if accepted | Accepted and correct | Slots | Attempts | Tokens |
|---|---|---|---|---|---|---|
| random | 45.1 | 97.4 | 43.9 | 26.81 | 27.51 | 2371 |
| fixed | 63.3 | 90.1 | 57.0 | 21.19 | 21.73 | 1839 |
| targeted | 53.9 | 95.7 | 51.6 | 23.25 | 23.84 | 2043 |

| Token cap | Order | Exact | Mean slots | Mean attempts | Mean tokens | Max tokens | Mean unused |
|---|---|---|---|---|---|---|---|
| 3600 | random | 47.7 | 6.18 | 6.33 | 543 | 1856 | 3057 |
| 4000 | random | 60.5 | 10.9 | 11.14 | 947 | 2284 | 3053 |
| 4800 | random | 73.3 | 20.36 | 20.78 | 1739 | 2883 | 3061 |
| 3600 | fixed | 60.2 | 5.73 | 6.02 | 559 | 1299 | 3041 |
| 4000 | fixed | 64.1 | 10.48 | 10.84 | 941 | 1928 | 3059 |
| 4800 | fixed | 76.6 | 20.12 | 20.62 | 1713 | 2367 | 3087 |
| 3600 | targeted | 57.0 | 5.75 | 6.04 | 567 | 1299 | 3033 |
| 4000 | targeted | 68.8 | 10.0 | 10.31 | 920 | 1783 | 3080 |
| 4800 | targeted | 79.7 | 19.67 | 20.14 | 1723 | 2637 | 3077 |
