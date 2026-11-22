# Notebook 06 (phase D campaign), Kaggle version 1 — results

Source: Kaggle kernel `axelphilippe/notebook85c9e5515c`, version 1 ("Phase D campaign sourced Mars rates"), GPU T4 x2, Python 3.13.16, torch 2.11.0+cu130. "Successfully ran in 4914.8s". Output `results_phase_d.zip` (`results/phase_d_summary.csv`) on Kaggle. Transcribed 2026-11-22 19:20 Paris from the run log.
3 seeds × 200 trials per point. Loss = accuracy drop in points vs the same model/format without flips (fp32_clip compared to clean fp32). R5_pass = upper end of 95 % CI ≤ 1 pt. R3_pass = lower end of recall@20 CI ≥ 80.

| model | format | scenario | BER | loss pts ± CI | recall@20 ± CI | R5 | R3 |
|---|---|---|---|---|---|---|---|
| baseline | int8 | quiet_max_1d | 3.35e-7 | −0.03 ± 0.08 | 96.96 ± 2.63 | pass | pass |
| baseline | int8 | quiet_min_1d | 8.72e-7 | 0.01 ± 0.15 | 96.95 ± 2.61 | pass | pass |
| baseline | int8 | storm_day_1h | 9.22e-7 | 0.07 ± 0.42 | 96.90 ± 2.80 | pass | pass |
| baseline | int8 | storm_peak_1h | 2.24e-6 | 0.61 ± 0.24 | 96.51 ± 2.58 | pass | pass |
| baseline | int8 | storm_day_12h | 1.11e-5 | 1.68 ± 0.98 | 96.10 ± 2.32 | fail | pass |
| baseline | int8 | storm_day_24h | 2.21e-5 | 2.43 ± 1.31 | 95.64 ± 1.02 | fail | pass |
| baseline | fp32_clip | quiet_max_1d | 3.35e-7 | 0.06 ± 0.04 | 96.83 ± 1.48 | pass | pass |
| baseline | fp32_clip | quiet_min_1d | 8.72e-7 | 0.08 ± 0.10 | 96.82 ± 1.51 | pass | pass |
| baseline | fp32_clip | storm_day_1h | 9.22e-7 | 0.10 ± 0.06 | 96.81 ± 1.51 | pass | pass |
| baseline | fp32_clip | storm_peak_1h | 2.24e-6 | 0.22 ± 0.11 | 96.76 ± 1.36 | pass | pass |
| baseline | fp32_clip | storm_day_12h | 1.11e-5 | 1.04 ± 0.29 | 96.32 ± 1.61 | fail | pass |
| baseline | fp32_clip | storm_day_24h | 2.21e-5 | 2.09 ± 0.44 | 95.78 ± 1.60 | fail | pass |
| recipe (ctrl) | int8 | quiet_max_1d | 3.35e-7 | −0.04 ± 0.04 | 96.90 ± 0.86 | pass | pass |
| recipe (ctrl) | int8 | quiet_min_1d | 8.72e-7 | −0.07 ± 0.13 | 96.92 ± 0.86 | pass | pass |
| recipe (ctrl) | int8 | storm_day_1h | 9.22e-7 | −0.02 ± 0.10 | 96.88 ± 0.93 | pass | pass |
| recipe (ctrl) | int8 | storm_peak_1h | 2.24e-6 | 0.33 ± 0.44 | 96.56 ± 0.81 | pass | pass |
| recipe (ctrl) | int8 | storm_day_12h | 1.11e-5 | 1.04 ± 1.43 | 96.14 ± 0.72 | fail | pass |
| recipe (ctrl) | int8 | storm_day_24h | 2.21e-5 | 1.74 ± 1.47 | 95.67 ± 1.35 | fail | pass |
| recipe (ctrl) | fp32_clip | quiet_max_1d | 3.35e-7 | 0.02 ± 0.07 | 96.94 ± 1.77 | pass | pass |
| recipe (ctrl) | fp32_clip | quiet_min_1d | 8.72e-7 | 0.03 ± 0.15 | 96.94 ± 1.88 | pass | pass |
| recipe (ctrl) | fp32_clip | storm_day_1h | 9.22e-7 | 0.03 ± 0.08 | 96.95 ± 1.81 | pass | pass |
| recipe (ctrl) | fp32_clip | storm_peak_1h | 2.24e-6 | 0.13 ± 0.06 | 96.90 ± 1.71 | pass | pass |
| recipe (ctrl) | fp32_clip | storm_day_12h | 1.11e-5 | 1.02 ± 0.79 | 96.46 ± 1.77 | fail | pass |
| recipe (ctrl) | fp32_clip | storm_day_24h | 2.21e-5 | 1.94 ± 0.55 | 96.01 ± 1.59 | fail | pass |

R4: int8 size 1.533 MB (threshold 5 MB) — pass.
Verdict: R3 pass in all scenarios; R5 pass with daily scrubbing in quiet conditions and hourly scrubbing during the worst recorded SEP day (14 Jul 2000); 12 h scrubbing fails. Scrub intervals between 1 h and 12 h not measured.
Limitation: the test set was used in phase C to choose the recipe; no fresh hold-out remains.
