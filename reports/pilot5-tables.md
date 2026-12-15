# Pilot 5 | Measurement tables

All accuracy, coverage, recall, F1 and ECE figures are percentages. Three main conditions share 24 panels. Auxiliary conditions share four. [Main study](pilot5.md) · [Curves CSV](pilot5-curves.csv) · [Full metrics](pilot5.json)

## Eight responses per decision

Base and tight are seen instructions. New uses an instruction excluded from training, development and calibration. Except for control, models train on base and tight. Hard routing only produces labels. Selected denotes the development decision and may repeat a baseline.

| Method | Base | Tight | New | New F1 | New family | New ECE | New NLL |
|---|---|---|---|---|---|---|---|
| control | 96.4 | 62.0 | 81.8 | 80.3 | 96.4 | 6.7 | 0.63 |
| raw | 92.7 | 85.4 | 78.1 | 73.9 | 98.4 | 6.4 | 0.824 |
| normalized | 85.9 | 80.2 | 74.0 | 69.4 | 94.3 | 16.7 | 1.671 |
| processed | 65.1 | 56.8 | 52.6 | 44.2 | 77.1 | 21.8 | 1.711 |
| behaviour | 50.5 | 47.4 | 42.7 | 40.7 | 60.9 | 8.1 | 1.561 |
| joint | 91.1 | 85.9 | 79.7 | 75.7 | 96.9 | 5.7 | 0.804 |
| hard_family | 77.1 | 63.5 | 52.6 | 47.5 | 77.1 | — | — |
| hierarchy | 79.2 | 63.5 | 52.6 | 47.5 | 77.1 | 8.1 | 1.363 |
| specialist | 92.7 | 85.4 | 78.1 | 73.9 | 98.4 | 6.3 | 0.825 |
| equal | 91.1 | 86.5 | 79.2 | 75.3 | 96.9 | 7.4 | 0.796 |
| selected | 92.7 | 85.4 | 78.1 | 73.9 | 98.4 | 6.4 | 0.824 |
| attention | 90.1 | 89.1 | 78.1 | 76.6 | 91.7 | 15.1 | 0.94 |
| contrastive | 91.1 | 89.6 | 76.6 | 74.4 | 91.1 | 15.6 | 0.865 |
| hybrid | 94.3 | 88.0 | 81.2 | 77.9 | 95.8 | 12.5 | 1.04 |

## Unseen instruction across budgets

| Slots | Groups | Episodes | Tokens | Usable | Control | Augmented | Joint | Attention | Hybrid |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 24 | 192 | 141 | 1.0 | 42.7 | 46.9 | 46.9 | 44.3 | 46.9 |
| 2 | 24 | 192 | 282 | 2.0 | 53.6 | 48.4 | 50.5 | 52.1 | 53.1 |
| 4 | 24 | 192 | 562 | 3.99 | 66.1 | 67.2 | 68.2 | 65.6 | 69.8 |
| 8 | 24 | 192 | 1121 | 7.99 | 81.8 | 78.1 | 79.7 | 78.1 | 81.2 |
| 16 | 12 | 96 | 2243 | 15.98 | 82.3 | 83.3 | 85.4 | 87.5 | 85.4 |
| 24 | 8 | 64 | 3364 | 23.97 | 85.9 | 85.9 | 84.4 | 87.5 | 85.9 |
| 32 | 6 | 48 | 4486 | 31.96 | 85.4 | 87.5 | 87.5 | 91.7 | 87.5 |
| 64 | 3 | 24 | 8971 | 63.92 | 87.5 | 87.5 | 87.5 | 87.5 | 87.5 |

Intervals are suppressed below twelve groups. A 64-slot estimate uses only three groups. The 24-slot partition differs from the prefixes used in 64-slot stopping.

## Exact recall per deployment, unseen instruction at eight slots

| Deployment | control | raw | joint | hard_family | specialist | attention | hybrid |
|---|---|---|---|---|---|---|---|
| Smol360 | 100.0 | 100.0 | 95.8 | 20.8 | 100.0 | 100.0 | 100.0 |
| Qwen500 | 20.8 | 0.0 | 0.0 | 0.0 | 0.0 | 29.2 | 8.3 |
| Coder500 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 95.8 | 100.0 |
| LFM350 | 95.8 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| LFM700 | 100.0 | 75.0 | 95.8 | 58.3 | 75.0 | 70.8 | 91.7 |
| Qwen1500 | 83.3 | 70.8 | 66.7 | 66.7 | 70.8 | 66.7 | 70.8 |
| Coder1500 | 75.0 | 79.2 | 79.2 | 75.0 | 79.2 | 62.5 | 79.2 |
| Granite2B | 79.2 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | 100.0 |

## Fine discrimination

The first value is exact eight-way recall for these sources. The second restricts the same scores to the named candidate subset. Pair membership is privileged information.

| Candidates | Augmented | Soft family | Specialist | Joint | Contrastive | Hybrid |
|---|---|---|---|---|---|---|
| Qwen500 + Coder1500 | 39.6 / 97.9 | 37.5 / 95.8 | 39.6 / 97.9 | 39.6 / 95.8 | 43.8 / 95.8 | 43.8 / 97.9 |
| Qwen500 + Coder500 | 50.0 / 50.0 | 50.0 / 50.0 | 50.0 / 50.0 | 50.0 / 50.0 | 56.2 / 72.9 | 54.2 / 54.2 |
| Qwen1500 + Coder1500 | 75.0 / 77.1 | 70.8 / 77.1 | 75.0 / 77.1 | 72.9 / 79.2 | 64.6 / 79.2 | 75.0 / 81.2 |
| LFM350 + LFM700 | 87.5 / 89.6 | 79.2 / 79.2 | 87.5 / 89.6 | 97.9 / 97.9 | 85.4 / 89.6 | 95.8 / 95.8 |
| Qwen500 + Coder500 + Qwen1500 + Coder1500 | 62.5 / 62.5 | 60.4 / 60.4 | 62.5 / 62.5 | 61.5 / 62.5 | 60.4 / 70.8 | 64.6 / 66.7 |

## Verifiable behaviour, unseen instruction

Counts over 24 prompts per task and deployment. Denominators are usable answers. Code measures parsed solve(xs) signature, line limit and absence of a fence. Constraint measures the six-word form. Neither measures semantic correctness. All other columns count exact parsed keys.

| Deployment | code | math | json | logic | debug | constraint | edge | priority |
|---|---|---|---|---|---|---|---|---|
| Coder1500 | 0/24 | 0/24 | 0/24 | 14/24 | 0/24 | 0/24 | 0/24 | 2/24 |
| Coder500 | 0/24 | 0/24 | 0/24 | 12/24 | 0/24 | 0/24 | 0/24 | 1/24 |
| Granite2B | 4/24 | 0/24 | 1/24 | 9/24 | 1/24 | 0/24 | 0/24 | 4/24 |
| LFM350 | 0/24 | 0/24 | 0/24 | 0/24 | 0/24 | 0/24 | 0/24 | 0/24 |
| LFM700 | 20/24 | 0/24 | 0/23 | 0/24 | 0/24 | 0/24 | 0/24 | 0/24 |
| Qwen1500 | 8/24 | 0/24 | 0/24 | 14/24 | 2/24 | 0/24 | 0/24 | 1/24 |
| Qwen500 | 1/24 | 0/24 | 0/23 | 15/24 | 0/24 | 0/24 | 0/24 | 0/24 |
| Smol360 | 12/24 | 1/24 | 0/24 | 2/24 | 0/24 | 0/24 | 0/24 | 0/24 |

## Confidence and coverage, unseen instruction

| Method | Cutoff | Accepted | Coverage | Correct among accepted | Selective accuracy |
|---|---|---|---|---|---|
| control | 0.5 | 182 | 94.8 | 154 | 84.6 |
| control | 0.7 | 153 | 79.7 | 134 | 87.6 |
| control | 0.9 | 106 | 55.2 | 94 | 88.7 |
| control | 0.95 | 84 | 43.8 | 75 | 89.3 |
| raw | 0.5 | 175 | 91.1 | 146 | 83.4 |
| raw | 0.7 | 150 | 78.1 | 130 | 86.7 |
| raw | 0.9 | 112 | 58.3 | 101 | 90.2 |
| raw | 0.95 | 86 | 44.8 | 77 | 89.5 |
| joint | 0.5 | 176 | 91.7 | 148 | 84.1 |
| joint | 0.7 | 151 | 78.6 | 132 | 87.4 |
| joint | 0.9 | 113 | 58.9 | 102 | 90.3 |
| joint | 0.95 | 95 | 49.5 | 90 | 94.7 |
| attention | 0.5 | 186 | 96.9 | 148 | 79.6 |
| attention | 0.7 | 171 | 89.1 | 140 | 81.9 |
| attention | 0.9 | 153 | 79.7 | 135 | 88.2 |
| attention | 0.95 | 142 | 74.0 | 127 | 89.4 |
| hybrid | 0.5 | 186 | 96.9 | 153 | 82.3 |
| hybrid | 0.7 | 173 | 90.1 | 145 | 83.8 |
| hybrid | 0.9 | 155 | 80.7 | 139 | 89.7 |
| hybrid | 0.95 | 148 | 77.1 | 134 | 90.5 |

Sequential decisions require the same leader at two successive checkpoints and at least .90 confidence at the later checkpoint, starting at four slots.

| Method | Limit | Accepted | Coverage | Selective accuracy | Mean slots |
|---|---|---|---|---|---|
| attention | 8 | 127 | 66.1 | 89.0 | 7.0 |
| attention | 64 | 20 | 83.3 | 95.0 | 25.17 |
| control | 8 | 98 | 51.0 | 87.8 | 7.23 |
| control | 64 | 16 | 66.7 | 87.5 | 27.67 |
| hybrid | 8 | 142 | 74.0 | 86.6 | 6.4 |
| hybrid | 64 | 22 | 91.7 | 86.4 | 13.83 |
| joint | 8 | 114 | 59.4 | 86.0 | 6.5 |
| joint | 64 | 19 | 79.2 | 78.9 | 21.33 |
| raw | 8 | 103 | 53.6 | 88.3 | 6.75 |
| raw | 64 | 19 | 79.2 | 84.2 | 20.33 |
| selected | 8 | 103 | 53.6 | 88.3 | 6.75 |
| selected | 64 | 19 | 79.2 | 84.2 | 20.33 |

## Paired auxiliary shifts

Four matched panels, 32 episodes per condition. Each row compares exactly those panels with base. Agent simulates a worker message. Cool changes temperature alone. Fold retains native turn delimiters and places system text inside the user message.

| Change | Method | Matched base | Changed |
|---|---|---|---|
| agent | control | 96.9 | 56.2 |
| agent | hybrid | 90.6 | 68.8 |
| agent | joint | 84.4 | 62.5 |
| agent | raw | 87.5 | 65.6 |
| cool | control | 96.9 | 96.9 |
| cool | hybrid | 90.6 | 87.5 |
| cool | joint | 84.4 | 84.4 |
| cool | raw | 87.5 | 87.5 |
| fold | control | 96.9 | 81.2 |
| fold | hybrid | 90.6 | 81.2 |
| fold | joint | 84.4 | 78.1 |
| fold | raw | 87.5 | 78.1 |

## Unknowns, eight slots

AUROC uses higher maximum probability to indicate known. False accepts use the same .90 threshold as known coverage. Liquid was withheld as a family from a six-class refit. Coder7B was withheld from the eight-class detector.

| Omitted | Instruction | AUROC | Unknown episodes | False accepts % | Known coverage | Known selective accuracy |
|---|---|---|---|---|---|---|
| Liquid | base | 0.692 | 48 | 18.8 | 54.9 | 100.0 |
| Liquid | new | 0.571 | 48 | 39.6 | 52.8 | 82.9 |
| Liquid | tight | 0.522 | 48 | 31.2 | 37.5 | 100.0 |
| Coder7B | base | 0.868 | 24 | 4.2 | 65.6 | 100.0 |
| Coder7B | new | 0.884 | 24 | 0.0 | 58.3 | 90.2 |
