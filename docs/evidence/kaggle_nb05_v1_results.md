# Notebook 05 (baseline vs FAT vs control, one run), Kaggle results

Source: Kaggle kernel `axelphilippe/notebookfd8c3765a5`, version 1 ("FAT vs control one env"), GPU T4 x2, Python 3.13.16, torch 2.11.0+cu130, torchvision 0.26.0+cu130. "Successfully ran in 4655.0s", exit codes [0, 0]. Output `results_phase_c_fat_ctrl.zip` (52,361,323 bytes) on Kaggle. Transcribed 2026-11-22 16:20 Paris.
Priority = fsg, fse, fss. C1: E4 82.81 ± 2.76 % (identical to nb01).

Accuracy at BER 1e-4, per seed:

| format | seed | baseline | ctrl (BER 0) | fat (BER 1e-4) |
|---|---|---|---|---|
| fp32_clip | 0 | 0.7351 | 0.7555 | 0.7472 |
| fp32_clip | 1 | 0.7266 | 0.7257 | 0.7306 |
| fp32_clip | 2 | 0.7232 | 0.7262 | 0.7426 |
| int8 | 0 | 0.7129 | 0.7433 | 0.7375 |
| int8 | 1 | 0.7059 | 0.7266 | 0.7329 |
| int8 | 2 | 0.7042 | 0.7236 | 0.7275 |

Means ± 95 % CI (n = 3): int8 @1e-4 baseline 70.77 ± 1.15, ctrl 73.12 ± 2.64, fat 73.26 ± 1.25; fp32_clip @1e-4 baseline 72.83 ± 1.52, ctrl 73.58 ± 4.24, fat 74.01 ± 2.13. recall@20 int8 @1e-4: baseline 88.87, ctrl 90.09, fat 90.31.
Clean int8: baseline 82.54, ctrl 83.41, fat 83.16.

Conclusion: FAT − ctrl changes sign across seeds (int8: −0.58, +0.63, +0.39 pts) → no measurable effect of flips during training. The nb02 gain came from 10 extra epochs with INT8 weights.
Note: baseline int8 @1e-4 differs from nb02 (70.77 vs 72.29) because the flip RNG stream changed (fp32 format no longer run first). Compare only within a run.
