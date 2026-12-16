# Pilot 6 | Comparison tables

Percentages except counts, token use, NLL, and AUROC. All exact scores force one of ten labels. Missing evidence retains the decision in the denominator. [Study](pilot6.md) · [CSV](pilot6-curves.csv) · [Full metrics](pilot6.json)

## Blind system at eight responses

Challenge uses both question choice and reconsideration. Weighted changes only scoring. Selected_raw uses only the chosen order. Global uses uniform utility. Adaptive uses posterior pair weights. Neural means average three seeds.

| Method | Exact | F1 | Family | Worst model | Qwen500 recall | Qwen500 precision | ECE | NLL | Tokens | Valid |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | 76.8 | 76.4 | 92.2 | 57.5 | 60.0 | 80.0 | 5.0 | 0.694 | 724 | 7.99 |
| weighted | 74.8 | 74.7 | 91.2 | 55.0 | 57.5 | 79.3 | 8.9 | 0.772 | 724 | 7.99 |
| selected_raw | 79.2 | 79.0 | 94.0 | 60.0 | 70.0 | 77.8 | 2.4 | 0.591 | 731 | 7.99 |
| challenge | 78.0 | 78.2 | 92.8 | 62.5 | 72.5 | 87.9 | 7.4 | 0.673 | 731 | 7.99 |
| global | 79.0 | 78.8 | 93.2 | 62.5 | 65.0 | 72.2 | 2.3 | 0.591 | 724 | 7.98 |
| adaptive | 79.8 | 79.5 | 94.0 | 60.0 | 67.5 | 77.1 | 1.6 | 0.537 | 731 | 7.99 |
| bge | 65.0 | 63.9 | 85.5 | 22.5 | 37.5 | 71.4 | 10.3 | 1.04 | 724 | 7.99 |
| attention | 67.8 | 66.4 | 89.2 | 30.0 | 30.0 | 50.0 | 4.3 | 0.92 | 724 | 7.99 |
| reliable_attn | 68.2 | 67.0 | 89.0 | 30.0 | 30.0 | 50.0 | 4.8 | 0.925 | 724 | 7.99 |
| contrastive | 67.2 | 66.0 | 88.2 | 30.0 | 30.0 | 66.7 | 5.3 | 0.911 | 724 | 7.99 |
| hybrid | 77.5 | 76.9 | 94.5 | 42.5 | 42.5 | 73.9 | 2.5 | 0.598 | 724 | 7.99 |
| challenge_hybrid | 79.8 | 79.6 | 94.5 | 57.5 | 57.5 | 82.1 | 3.5 | 0.581 | 731 | 7.99 |

## Exact recall by model

| Deployment | fixed | challenge | weighted | selected_raw | attention | contrastive | bge | hybrid |
|---|---|---|---|---|---|---|---|---|
| Smol360 | 100.0 | 100.0 | 100.0 | 100.0 | 97.5 | 97.5 | 97.5 | 100.0 |
| Qwen500 | 60.0 | 72.5 | 57.5 | 70.0 | 30.0 | 30.0 | 37.5 | 42.5 |
| Coder500 | 90.0 | 82.5 | 82.5 | 90.0 | 75.0 | 75.0 | 80.0 | 92.5 |
| LFM350 | 85.0 | 82.5 | 82.5 | 92.5 | 87.5 | 85.0 | 85.0 | 85.0 |
| LFM700 | 90.0 | 82.5 | 92.5 | 82.5 | 92.5 | 87.5 | 57.5 | 90.0 |
| Qwen1500 | 57.5 | 62.5 | 55.0 | 60.0 | 60.0 | 60.0 | 22.5 | 60.0 |
| Coder1500 | 67.5 | 75.0 | 72.5 | 62.5 | 35.0 | 40.0 | 50.0 | 70.0 |
| Granite2B | 60.0 | 67.5 | 65.0 | 65.0 | 70.0 | 72.5 | 70.0 | 77.5 |
| Coder7B | 85.0 | 82.5 | 72.5 | 92.5 | 72.5 | 72.5 | 75.0 | 87.5 |
| Qwen7B | 72.5 | 72.5 | 67.5 | 77.5 | 57.5 | 52.5 | 75.0 | 70.0 |

## Within-family discrimination

Eight answers, blind instruction. Each pair contributes 80 decisions. Restricted means the true pair was supplied to the same fitted classifier.

| Method | Pair | Exact | Swaps | Restricted |
|---|---|---|---|---|
| fixed | Qwen500 + Coder500 | 75.0 | 11 | 85.0 |
| fixed | Qwen500 + Coder1500 | 63.7 | 8 | 85.0 |
| fixed | LFM350 + LFM700 | 87.5 | 4 | 92.5 |
| fixed | Qwen1500 + Coder1500 | 62.5 | 7 | 82.5 |
| fixed | Coder7B + Qwen7B | 78.8 | 11 | 85.0 |
| challenge | Qwen500 + Coder500 | 77.5 | 6 | 88.8 |
| challenge | Qwen500 + Coder1500 | 73.8 | 7 | 88.8 |
| challenge | LFM350 + LFM700 | 82.5 | 4 | 93.8 |
| challenge | Qwen1500 + Coder1500 | 68.8 | 11 | 81.2 |
| challenge | Coder7B + Qwen7B | 77.5 | 11 | 81.2 |
| attention | Qwen500 + Coder500 | 52.5 | 12 | 78.8 |
| attention | Qwen500 + Coder1500 | 32.5 | 10 | 73.8 |
| attention | LFM350 + LFM700 | 90.0 | 5 | 92.5 |
| attention | Qwen1500 + Coder1500 | 47.5 | 6 | 86.2 |
| attention | Coder7B + Qwen7B | 65.0 | 13 | 77.5 |
| hybrid | Qwen500 + Coder500 | 67.5 | 17 | 77.5 |
| hybrid | Qwen500 + Coder1500 | 56.2 | 7 | 86.2 |
| hybrid | LFM350 + LFM700 | 87.5 | 6 | 92.5 |
| hybrid | Qwen1500 + Coder1500 | 65.0 | 8 | 86.2 |
| hybrid | Coder7B + Qwen7B | 78.8 | 12 | 82.5 |

## Conditions and matched comparisons

Blind uses all 40 panels. Base and old use eight, folded, cool and language use four. The minimum across columns mixes panel subsets. Matched base scores below isolate each auxiliary change.

| Method | blind | base | old | fold | cool | words | Lowest |
|---|---|---|---|---|---|---|---|
| fixed | 76.8 | 85.0 | 68.8 | 57.5 | 90.0 | 45.0 | 45.0 |
| weighted | 74.8 | 81.2 | 70.0 | 67.5 | 82.5 | 42.5 | 42.5 |
| selected_raw | 79.2 | 85.0 | 72.5 | 62.5 | 87.5 | 32.5 | 32.5 |
| challenge | 78.0 | 82.5 | 75.0 | 67.5 | 85.0 | 47.5 | 47.5 |
| global | 79.0 | 86.2 | 77.5 | 62.5 | 85.0 | 37.5 | 37.5 |
| adaptive | 79.8 | 85.0 | 75.0 | 57.5 | 87.5 | 35.0 | 35.0 |
| bge | 65.0 | 76.2 | 53.8 | 52.5 | 80.0 | 32.5 | 32.5 |
| attention | 67.8 | 75.0 | 65.0 | 62.5 | 80.0 | 25.0 | 25.0 |
| reliable_attn | 68.2 | 75.0 | 65.0 | 62.5 | 80.0 | 25.0 | 25.0 |
| contrastive | 67.2 | 76.2 | 65.0 | 62.5 | 77.5 | 20.0 | 20.0 |
| hybrid | 77.5 | 83.8 | 71.2 | 62.5 | 85.0 | 37.5 | 37.5 |
| challenge_hybrid | 79.8 | 85.0 | 77.5 | 62.5 | 87.5 | 35.0 | 35.0 |

| Method | Change | Reference | Matched reference | Changed |
|---|---|---|---|---|
| fixed | base | blind | 77.5 | 85.0 |
| fixed | cool | base | 82.5 | 90.0 |
| fixed | fold | base | 82.5 | 57.5 |
| fixed | old | base | 85.0 | 68.8 |
| fixed | words | base | 82.5 | 45.0 |
| challenge | base | blind | 76.2 | 82.5 |
| challenge | cool | base | 80.0 | 85.0 |
| challenge | fold | base | 80.0 | 67.5 |
| challenge | old | base | 82.5 | 75.0 |
| challenge | words | base | 80.0 | 47.5 |
| attention | base | blind | 68.8 | 75.0 |
| attention | cool | base | 67.5 | 80.0 |
| attention | fold | base | 67.5 | 62.5 |
| attention | old | base | 75.0 | 65.0 |
| attention | words | base | 67.5 | 25.0 |
| hybrid | base | blind | 75.0 | 83.8 |
| hybrid | cool | base | 77.5 | 85.0 |
| hybrid | fold | base | 77.5 | 62.5 |
| hybrid | old | base | 83.8 | 71.2 |
| hybrid | words | base | 77.5 | 37.5 |

## Budget curves on the blind system

Each longer decision averages disjoint eight-answer blocks. Different horizons reuse answers. Only five groups remain at 64.

| Slots | Episodes | fixed | challenge | weighted | selected_raw | attention | contrastive | bge | hybrid |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 400 | 59.0 | 59.5 | 59.5 | 59.0 | 51.5 | 52.2 | 45.8 | 60.5 |
| 8 | 400 | 76.8 | 78.0 | 74.8 | 79.2 | 67.8 | 67.2 | 65.0 | 77.5 |
| 16 | 200 | 90.5 | 92.5 | 87.5 | 92.0 | 82.5 | 83.0 | 78.0 | 91.5 |
| 32 | 100 | 92.0 | 94.0 | 91.0 | 94.0 | 92.0 | 94.0 | 89.0 | 96.0 |
| 64 | 50 | 100.0 | 100.0 | 100.0 | 100.0 | 96.0 | 94.0 | 94.0 | 100.0 |

## Coverage, errors and abstention

| Method | Threshold | Accepted | Coverage | Selective accuracy | Incorrect accepted |
|---|---|---|---|---|---|
| fixed | 0.5 | 342 | 85.5 | 81.6 | 63 |
| fixed | 0.7 | 267 | 66.8 | 88.4 | 31 |
| fixed | 0.9 | 187 | 46.8 | 96.3 | 7 |
| fixed | 0.95 | 167 | 41.8 | 97.0 | 5 |
| challenge | 0.5 | 314 | 78.5 | 87.6 | 39 |
| challenge | 0.7 | 209 | 52.2 | 93.8 | 13 |
| challenge | 0.9 | 110 | 27.5 | 98.2 | 2 |
| challenge | 0.95 | 80 | 20.0 | 100.0 | 0 |
| attention | 0.5 | 277 | 69.2 | 80.9 | 53 |
| attention | 0.7 | 195 | 48.8 | 87.2 | 25 |
| attention | 0.9 | 98 | 24.5 | 95.9 | 4 |
| attention | 0.95 | 53 | 13.2 | 100.0 | 0 |
| hybrid | 0.5 | 340 | 85.0 | 84.1 | 54 |
| hybrid | 0.7 | 261 | 65.2 | 91.2 | 23 |
| hybrid | 0.9 | 198 | 49.5 | 94.9 | 10 |
| hybrid | 0.95 | 169 | 42.2 | 97.0 | 5 |

| Method | Stop rule | Accepted | Coverage | Selective accuracy | Branch disagreement | Unstable |
|---|---|---|---|---|---|---|
| fixed | persistent | 150 | 37.5 | 97.3 | 33.2 | 48.5 |
| fixed | veto | 132 | 33.0 | 97.7 | 33.2 | 48.5 |
| challenge | persistent | 101 | 25.2 | 99.0 | 33.0 | 45.2 |
| challenge | veto | 99 | 24.8 | 99.0 | 33.0 | 45.2 |

## Unknown sources at eight answers

Each unknown source contributes 40 decisions. FR is known false rejection. FA is unknown false acceptance. Distance is shared within an order. Singleton decisions use conformal candidate sets. No threshold was selected on either unknown.

| Method | Rule | Known accuracy if accepted | Coverage | FR | Tiny FA | Danube FA | Tiny AUROC | Danube AUROC |
|---|---|---|---|---|---|---|---|---|
| attention | confidence | 95.9 | 24.5 | 75.5 | 57.5 | 55.0 | 0.24 | 0.275 |
| attention | distance | 65.0 | 90.8 | 9.3 | 97.5 | 80.0 | 0.903 | 0.892 |
| attention | energy | 70.9 | 86.8 | 13.2 | 100.0 | 100.0 | 0.186 | 0.184 |
| attention | singleton | 86.1 | 37.8 | 62.3 | 92.5 | 95.0 | — | — |
| bge | confidence | 100.0 | 12.8 | 87.2 | 92.5 | 77.5 | 0.041 | 0.08 |
| bge | distance | 62.0 | 90.8 | 9.3 | 97.5 | 80.0 | 0.903 | 0.892 |
| bge | energy | 67.6 | 91.0 | 9.0 | 100.0 | 100.0 | 0.01 | 0.029 |
| bge | singleton | 82.1 | 16.8 | 83.2 | 97.5 | 85.0 | — | — |
| challenge | confidence | 98.2 | 27.5 | 72.5 | 82.5 | 52.5 | 0.149 | 0.325 |
| challenge | distance | 75.6 | 87.0 | 13.0 | 72.5 | 40.0 | 0.871 | 0.856 |
| challenge | energy | 86.0 | 82.2 | 17.8 | 100.0 | 97.5 | 0.028 | 0.129 |
| challenge | singleton | 74.1 | 29.0 | 71.0 | 65.0 | 62.5 | — | — |
| challenge_hybrid | confidence | 95.3 | 47.8 | 52.2 | 92.5 | 77.5 | 0.12 | 0.241 |
| challenge_hybrid | distance | 77.9 | 87.0 | 13.0 | 72.5 | 40.0 | 0.871 | 0.856 |
| challenge_hybrid | energy | 85.9 | 83.5 | 16.5 | 100.0 | 100.0 | 0.018 | 0.055 |
| challenge_hybrid | singleton | 73.1 | 45.5 | 54.5 | 90.0 | 72.5 | — | — |
| fixed | confidence | 96.3 | 46.8 | 53.2 | 97.5 | 97.5 | 0.05 | 0.113 |
| fixed | distance | 74.4 | 90.8 | 9.3 | 97.5 | 80.0 | 0.903 | 0.892 |
| fixed | energy | 81.3 | 85.5 | 14.5 | 100.0 | 100.0 | 0.009 | 0.029 |
| fixed | singleton | 94.7 | 37.5 | 62.5 | 97.5 | 92.5 | — | — |
| hybrid | confidence | 94.9 | 49.5 | 50.5 | 100.0 | 97.5 | 0.06 | 0.128 |
| hybrid | distance | 75.2 | 90.8 | 9.3 | 97.5 | 80.0 | 0.903 | 0.892 |
| hybrid | energy | 83.1 | 81.2 | 18.8 | 100.0 | 100.0 | 0.012 | 0.027 |
| hybrid | singleton | 88.6 | 48.2 | 51.8 | 95.0 | 85.0 | — | — |
