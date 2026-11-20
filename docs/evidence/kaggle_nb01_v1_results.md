# Notebook 01, Kaggle version 1 — results (transcribed from the run log)

Source: Kaggle kernel `axelphilippe/notebook8c921dc061`, version 1 ("Phase B baselines E1-E4"),
GPU T4 x2, latest container (Python 3.13.16, torch 2.11.0+cu130). Status: "Successfully ran in 13010.9s".
Both training queues exited with code 0. Full per-run artifacts (metrics.json, test_predictions.csv,
train_log.csv, best.pt) are in that version's Output (`results/`, `results_small.zip`, 363,708 bytes).
Transcribed from the log on 2026-11-20 21:25 Paris; raw `results/all_runs.csv` copied verbatim from the Kaggle output viewer at 21:52 into `nb01_v1_all_runs.csv` (summary recomputed from it: identical).

Pre-training checks (log lines 19–77): original split → 1,614/1,614 test patches share a CTX image with
train, 195 overlap a train patch, R2 FAIL. Group split md5 7f132a537d31c456c9b75cae6fc8fd22 = repo copy; R2 PASS.

## All runs (test set; original split n_test = 1,614, group split n_test = 1,621)

| model | split | seed | test_acc | test_macro_f1 | best_val_acc | best_epoch | n_params | train_s |
|---|---|---|---|---|---|---|---|---|
| densenet161 | group | 0 | 0.835287 | 0.827524 | 0.856564 | 11 | 26,505,135 | 3956 |
| densenet161 | group | 1 | 0.843307 | 0.830447 | 0.855628 | 26 | 26,505,135 | 3939 |
| densenet161 | group | 2 | 0.850093 | 0.836028 | 0.853757 | 29 | 26,505,135 | 3946 |
| densenet161 | orig | 0 | 0.936803 | 0.934629 | 0.951718 | 28 | 26,505,135 | 3664 |
| densenet161 | orig | 1 | 0.944238 | 0.942477 | 0.947694 | 24 | 26,505,135 | 3661 |
| densenet161 | orig | 2 | 0.933086 | 0.931155 | 0.946456 | 18 | 26,505,135 | 3661 |
| mobilenet_v3_small | group | 0 | 0.840839 | 0.832711 | 0.824446 | 11 | 1,533,231 | 257 |
| mobilenet_v3_small | group | 1 | 0.822949 | 0.808174 | 0.809479 | 28 | 1,533,231 | 257 |
| mobilenet_v3_small | group | 2 | 0.820481 | 0.809294 | 0.823823 | 15 | 1,533,231 | 255 |
| resnet18 | group | 0 | 0.829735 | 0.814296 | 0.845650 | 24 | 11,184,207 | 557 |
| resnet18 | group | 1 | 0.843307 | 0.829730 | 0.844403 | 26 | 11,184,207 | 558 |
| resnet18 | group | 2 | 0.826650 | 0.808651 | 0.846897 | 24 | 11,184,207 | 558 |

## Summary (mean of 3 seeds, 95 % CI Student t, n = 3)

| model | split | acc % | ±CI | macro-F1 % | ±CI | INT8 MB |
|---|---|---|---|---|---|---|
| densenet161 | orig (E1) | 93.80 | 1.41 | 93.61 | 1.44 | 26.51 |
| densenet161 | group (E2) | 84.29 | 1.84 | 83.13 | 1.07 | 26.51 |
| resnet18 | group (E3) | 83.32 | 2.20 | 81.76 | 2.71 | 11.18 |
| mobilenet_v3_small | group (E4) | 82.81 | 2.76 | 81.67 | 3.44 | 1.53 |

Note: the CI covers seed-to-seed variation only, not test-set sampling (binomial ±1.8 pts at n ≈ 1,620, p ≈ 0.84).
