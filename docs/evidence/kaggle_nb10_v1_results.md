# Notebook 10 — R6 reproduction of notebook 09b + site-split demo export

Source: Kaggle kernel `axelphilippe/notebookef61938627`, **version 2** (scriptVersionId 373515545), imported from `notebooks/10_r6_repro_and_demo.ipynb` on 24/11/2026 ~14:40 Paris. "Successfully ran in 5254.6s". Output `results_nb10.zip` (35,776,548 bytes) on Kaggle, not yet downloaded. Log transcribed 24/11/2026 16:05 Paris.

**Environment (logged):** Python 3.10.12, torch 2.0.0, torchvision 0.15.1, 2 × Tesla T4. Run time of the training + faults block: 85.1 min. Note: this is not the environment recorded for notebooks 01/02/05/06 (Python 3.13.16, torch 2.11); notebook 09b recorded no versions. The rerun is therefore a reproduction in a different software environment, not a bit-identical replay.

Code: identical to notebook 09b for split, training, faults (same scripts, seeds 0–2, 200 trials). `SITE_SPLIT_OK` (same md5 as the repository copy).

## R6 — headline numbers

| Quantity | nb09b (v1) | nb10 (this run) | Within 09b CI |
|---|---|---|---|
| E4' test accuracy (site split) | 75.88 ± 2.10 % (75.36 / 75.42 / 76.86) | 75.98 ± 2.96 % (76.73 / 74.61 / 76.61) | yes |
| Recall@20 %, baseline INT8, no flips | 92.79 ± 2.93 % | 90.48 ± 5.58 % (93.06 / 88.98 / 89.39) | yes |

Budget for 90 % recall (clean FP32, priority n = 245): baseline 16.6 / 19.2 / 19.3 %; recipe (ctrl) 18.0 / 18.2 / 17.7 %.

## Phase D, rerun (loss in points vs clean, mean ± 95 % CI over 3 seeds × 200 trials; recall@20 %)

| Tag | Format | Scenario | Loss | R5 (upper ≤ 1) | Recall@20 |
|---|---|---|---|---|---|
| baseline | fp32_clip | quiet_max_1d | 0.06 ± 0.14 | pass | 92.17 ± 6.14 |
| baseline | fp32_clip | quiet_min_1d | 0.11 ± 0.16 | pass | 92.15 ± 6.08 |
| baseline | fp32_clip | storm_day_1h | 0.09 ± 0.15 | pass | 92.15 ± 6.20 |
| baseline | fp32_clip | storm_peak_1h | 0.20 ± 0.12 | pass | 92.05 ± 6.09 |
| baseline | fp32_clip | storm_day_12h | 0.86 ± 0.89 | fail | 91.57 ± 5.15 |
| baseline | fp32_clip | storm_day_24h | 2.42 ± 0.96 | fail | 90.15 ± 5.68 |
| baseline | int8 | quiet_max_1d | -0.03 ± 0.13 | pass | 90.49 ± 5.55 |
| baseline | int8 | quiet_min_1d | -0.05 ± 0.22 | pass | 90.56 ± 5.58 |
| baseline | int8 | storm_day_1h | -0.06 ± 0.22 | pass | 90.57 ± 5.64 |
| baseline | int8 | storm_peak_1h | 0.30 ± 0.76 | **fail** (upper 1.06) | 90.41 ± 6.06 |
| baseline | int8 | storm_day_12h | 0.79 ± 1.49 | fail | 90.03 ± 6.00 |
| baseline | int8 | storm_day_24h | 1.35 ± 1.51 | fail | 89.34 ± 4.48 |
| recipe | fp32_clip | quiet_max_1d | 0.03 ± 0.10 | pass | 92.70 ± 0.39 |
| recipe | fp32_clip | quiet_min_1d | 0.06 ± 0.01 | pass | 92.64 ± 0.35 |
| recipe | fp32_clip | storm_day_1h | 0.04 ± 0.19 | pass | 92.67 ± 0.60 |
| recipe | fp32_clip | storm_peak_1h | 0.12 ± 0.42 | pass | 92.51 ± 0.63 |
| recipe | fp32_clip | storm_day_12h | 0.64 ± 0.73 | fail | 92.08 ± 0.33 |
| recipe | fp32_clip | storm_day_24h | 2.11 ± 0.28 | fail | 90.65 ± 1.53 |
| recipe | int8 | quiet_max_1d | 0.04 ± 0.08 | pass | 92.71 ± 3.94 |
| recipe | int8 | quiet_min_1d | 0.05 ± 0.15 | pass | 92.65 ± 3.88 |
| recipe | int8 | storm_day_1h | 0.04 ± 0.15 | pass | 92.68 ± 3.87 |
| recipe | int8 | storm_peak_1h | 0.47 ± 0.66 | **fail** (upper 1.13) | 92.29 ± 4.15 |
| recipe | int8 | storm_day_12h | 1.18 ± 1.11 | fail | 91.64 ± 4.16 |
| recipe | int8 | storm_day_24h | 1.79 ± 1.03 | fail | 90.87 ± 2.68 |

**Differences from 09b.** Same verdict in 22 of 24 cells. The two INT8 cells at the storm peak hour (80/min, 1 h scrub) passed in 09b (upper 0.94 baseline, 0.59 recipe) and fail here (1.06, 1.13): that scenario sits at the edge of the threshold and its verdict is not reproducible. At 12 h, two point estimates are now below 1 (0.86, 0.79, 0.64) while all four were above 1 in 09b.

## Per-class test accuracy, E4' (clean FP32, mean of 3 seeds; n = test patches)

aec 84.2 (177) · ael 81.2 (110) · cli 59.7 (182) · cra 94.1 (159) · **fse 27.2 (49)** · fsf 61.9 (84) · fsg 66.7 (92) · fss 71.8 (104) · mix 95.7 (86) · rid 77.8 (111) · rou 85.0 (40) · sfe 91.7 (44) · sfx 76.1 (141) · smo 84.7 (161) · tex 52.9 (63)

Slope streaks (`fse`, a priority class) are classified correctly only 27 % of the time, from 49 patches in 4 site groups.

## Demo export (site split, recipe seed 0, INT8, 300 test patches, one trial per scenario)

clean: flips 0, acc 0.750, rec20 1.000 · quiet_1d: flips 5, acc 0.750, rec20 1.000 · storm_1h: flips 7, acc 0.753, rec20 1.000 · storm_24h: flips 261, acc 0.750, rec20 1.000 · fp32_storm_1h: flips 41, acc 0.000, rec20 0.250, NaN outputs 297/300.
`demo_site.json`: 762,946 bytes, md5 `6a23c28f4c389e43e4380266cea0db93` (inside `results_nb10.zip` on Kaggle).
