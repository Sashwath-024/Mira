# Pilot 7 tables

All rates in percent. Unknown entries are accepted counts out of 56 each in order OLMo1B, Falcon1B, Smol135. Each order has 560 known episodes. Coverage and selective accuracy refer to knowns. Correct accepts use all knowns as denominator. Tokens include input and output. See [all detectors](pilot7-metrics.csv) for calibration coverage, rankings and source breakdowns.

## 4 slots

Pooled detector. Recoveries and regressions are changes in raw correctness against the shared shuffled order.

| Order | Slots | Tokens | Top 1 | Family | Worst recall | Recovered / lost | Coverage | Selective | Correct accepts | FA | Accepted by unknown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| fixed | 4.00 | 387.8 | 24.6 | 55.0 | 5.4 | 0 / 0 | 92.7 | 22.2 | 20.5 | 50.0 | [40, 43, 1] |
| global | 4.00 | 386.2 | 28.4 | 65.4 | 5.4 | 64 / 43 | 96.2 | 27.1 | 26.1 | 67.9 | [51, 53, 10] |
| adaptive | 4.00 | 407.9 | 32.0 | 70.0 | 0.0 | 79 / 38 | 97.7 | 30.5 | 29.8 | 64.3 | [43, 55, 10] |
| weak | 4.00 | 416.0 | 32.9 | 67.5 | 0.0 | 88 / 42 | 97.3 | 31.4 | 30.5 | 69.0 | [50, 54, 12] |
| portfolio | 4.00 | 412.5 | 32.3 | 68.6 | 3.6 | 84 / 41 | 93.2 | 30.5 | 28.4 | 58.9 | [43, 44, 12] |

## 6 slots

Pooled detector. Recoveries and regressions are changes in raw correctness against the shared shuffled order.

| Order | Slots | Tokens | Top 1 | Family | Worst recall | Recovered / lost | Coverage | Selective | Correct accepts | FA | Accepted by unknown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| fixed | 6.00 | 581.5 | 27.5 | 63.9 | 3.6 | 0 / 0 | 95.5 | 25.6 | 24.5 | 52.4 | [43, 42, 3] |
| global | 6.00 | 602.2 | 32.3 | 69.1 | 8.9 | 77 / 50 | 96.4 | 30.7 | 29.6 | 54.8 | [46, 41, 5] |
| adaptive | 6.00 | 618.7 | 36.6 | 73.0 | 1.8 | 99 / 48 | 96.8 | 35.1 | 33.9 | 55.4 | [46, 43, 4] |
| weak | 6.00 | 619.5 | 37.7 | 72.7 | 1.8 | 103 / 46 | 94.6 | 37.0 | 35.0 | 49.4 | [44, 35, 4] |
| portfolio | 6.00 | 623.1 | 36.1 | 72.3 | 1.8 | 96 / 48 | 95.5 | 35.0 | 33.4 | 50.6 | [46, 37, 2] |

## 8 slots

Pooled detector. Recoveries and regressions are changes in raw correctness against the shared shuffled order.

| Order | Slots | Tokens | Top 1 | Family | Worst recall | Recovered / lost | Coverage | Selective | Correct accepts | FA | Accepted by unknown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| fixed | 8.00 | 778.6 | 34.8 | 70.0 | 0.0 | 0 / 0 | 95.7 | 33.2 | 31.8 | 51.8 | [38, 47, 2] |
| global | 8.00 | 801.6 | 41.1 | 76.2 | 1.8 | 70 / 35 | 96.6 | 39.7 | 38.4 | 48.2 | [37, 43, 1] |
| adaptive | 8.00 | 795.5 | 43.4 | 76.1 | 1.8 | 73 / 25 | 96.1 | 42.0 | 40.4 | 41.1 | [30, 39, 0] |
| weak | 8.00 | 792.5 | 42.9 | 75.0 | 1.8 | 69 / 24 | 97.1 | 41.4 | 40.2 | 51.2 | [39, 45, 2] |
| portfolio | 8.00 | 790.5 | 42.3 | 75.2 | 1.8 | 69 / 27 | 95.7 | 40.3 | 38.6 | 54.2 | [45, 44, 2] |

## 10 slots

Pooled detector. Recoveries and regressions are changes in raw correctness against the shared shuffled order.

| Order | Slots | Tokens | Top 1 | Family | Worst recall | Recovered / lost | Coverage | Selective | Correct accepts | FA | Accepted by unknown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| fixed | 10.00 | 972.1 | 40.9 | 75.4 | 0.0 | 0 / 0 | 97.0 | 39.4 | 38.2 | 51.8 | [44, 43, 0] |
| global | 10.00 | 972.1 | 40.9 | 75.4 | 0.0 | 0 / 0 | 97.0 | 39.4 | 38.2 | 51.8 | [44, 43, 0] |
| adaptive | 10.00 | 972.1 | 40.9 | 75.4 | 0.0 | 0 / 0 | 97.0 | 39.4 | 38.2 | 51.8 | [44, 43, 0] |
| weak | 10.00 | 972.1 | 40.9 | 75.4 | 0.0 | 0 / 0 | 97.0 | 39.4 | 38.2 | 51.8 | [44, 43, 0] |
| portfolio | 10.00 | 972.1 | 40.9 | 75.4 | 0.0 | 0 / 0 | 97.0 | 39.4 | 38.2 | 51.8 | [44, 43, 0] |

## 1450 token ceiling

Pooled detector. Recoveries and regressions are changes in raw correctness against the shared shuffled order.

| Order | Slots | Tokens | Top 1 | Family | Worst recall | Recovered / lost | Coverage | Selective | Correct accepts | FA | Accepted by unknown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| fixed | 5.02 | 480.8 | 27.0 | 60.9 | 3.6 | 0 / 0 | 95.2 | 25.0 | 23.8 | 58.3 | [43, 50, 5] |
| global | 4.91 | 483.5 | 32.0 | 68.6 | 5.4 | 72 / 44 | 96.4 | 30.4 | 29.3 | 66.1 | [52, 47, 12] |
| adaptive | 4.82 | 497.2 | 35.0 | 72.7 | 1.8 | 93 / 48 | 97.1 | 33.6 | 32.7 | 64.9 | [49, 52, 8] |
| weak | 4.75 | 494.2 | 35.2 | 72.1 | 1.8 | 93 / 47 | 95.5 | 32.9 | 31.4 | 64.3 | [50, 50, 8] |
| portfolio | 4.78 | 498.9 | 33.6 | 70.7 | 1.8 | 87 / 50 | 93.2 | 33.1 | 30.9 | 56.5 | [45, 40, 10] |

## 1800 token ceiling

Pooled detector. Recoveries and regressions are changes in raw correctness against the shared shuffled order.

| Order | Slots | Tokens | Top 1 | Family | Worst recall | Recovered / lost | Coverage | Selective | Correct accepts | FA | Accepted by unknown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| fixed | 8.56 | 823.7 | 37.5 | 70.7 | 0.0 | 0 / 0 | 94.6 | 35.7 | 33.8 | 48.2 | [43, 38, 0] |
| global | 8.41 | 824.0 | 39.5 | 73.2 | 0.0 | 48 / 37 | 96.1 | 37.5 | 36.1 | 47.6 | [39, 39, 2] |
| adaptive | 8.43 | 820.9 | 42.1 | 73.8 | 1.8 | 50 / 24 | 97.9 | 41.6 | 40.7 | 53.0 | [43, 44, 2] |
| weak | 8.42 | 818.6 | 42.5 | 73.6 | 1.8 | 51 / 23 | 95.9 | 41.3 | 39.6 | 49.4 | [41, 38, 4] |
| portfolio | 8.44 | 818.9 | 41.4 | 72.9 | 1.8 | 47 / 25 | 92.9 | 40.4 | 37.5 | 54.2 | [50, 38, 3] |

## Six fixed questions

| Rejection score | Calibration | Coverage | Selective | Correct accepts | FA | Accepted by unknown | AUROC percentages |
|---|---:|---:|---:|---:|---:|---|---|
| confidence | 90.0 | 89.3 | 29.4 | 26.2 | 97.6 | [54, 54, 56] | 24.8 / 35.6 / 6.6 |
| danube_only | 90.0 | 96.8 | 26.4 | 25.5 | 54.8 | [44, 44, 4] | 77.6 / 78.1 / 98.8 |
| distance | 90.0 | 94.1 | 25.4 | 23.9 | 59.5 | [38, 41, 21] | 82.6 / 81.4 / 93.6 |
| pooled | 90.0 | 95.5 | 25.6 | 24.5 | 52.4 | [43, 42, 3] | 80.8 / 80.5 / 98.9 |
| reverse | 90.0 | 94.3 | 24.1 | 22.7 | 67.3 | [44, 50, 19] | 75.2 / 64.4 / 93.4 |
| tiny_only | 90.0 | 92.9 | 25.2 | 23.4 | 61.3 | [45, 49, 9] | 69.5 / 61.9 / 95.0 |

## Six-slot recall

| Item | fixed | global | adaptive | weak | portfolio |
|---|---:|---:|---:|---:|---:|
| Smol360 | 51.8 | 82.1 | 87.5 | 87.5 | 85.7 |
| Qwen500 | 3.6 | 8.9 | 21.4 | 17.9 | 17.9 |
| Coder500 | 35.7 | 44.6 | 50.0 | 53.6 | 48.2 |
| LFM350 | 26.8 | 44.6 | 48.2 | 44.6 | 50.0 |
| LFM700 | 10.7 | 8.9 | 10.7 | 12.5 | 8.9 |
| Qwen1500 | 25.0 | 25.0 | 19.6 | 35.7 | 17.9 |
| Coder1500 | 35.7 | 41.1 | 55.4 | 48.2 | 60.7 |
| Granite2B | 33.9 | 19.6 | 37.5 | 41.1 | 35.7 |
| Coder7B | 3.6 | 10.7 | 1.8 | 1.8 | 1.8 |
| Qwen7B | 48.2 | 37.5 | 33.9 | 33.9 | 33.9 |

## Six-slot question use over 560 known episodes

| Item | fixed | global | adaptive | weak | portfolio |
|---|---:|---:|---:|---:|---:|
| calculate | 350 | 560 | 335 | 264 | 280 |
| boundary | 360 | 70 | 72 | 70 | 70 |
| logic | 300 | 560 | 559 | 560 | 560 |
| structure | 260 | 230 | 535 | 559 | 560 |
| program | 340 | 560 | 556 | 560 | 560 |
| debug | 320 | 560 | 372 | 239 | 400 |
| priority | 320 | 60 | 62 | 65 | 60 |
| relation | 360 | 450 | 503 | 540 | 560 |
| writing | 380 | 150 | 206 | 343 | 150 |
| extract | 370 | 160 | 160 | 160 | 160 |
