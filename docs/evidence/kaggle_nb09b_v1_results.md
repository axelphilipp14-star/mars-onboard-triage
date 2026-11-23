# Notebook 09b (AN-002, site-level split, short version), Kaggle version 1 — results

Source: Kaggle kernel `axelphilippe/notebookef61938627`, version 1 ("AN-002 site split short"), GPU T4 x2, latest environment. Status "Successfully ran". Transcribed 2026-11-23 20:20 Paris from the run log. DenseNet-161 (E2') NOT run (GPU queue blocked the full notebook 09 for > 3 h).

Split checks (log): site split md5 89d518e554e281e360e62b130571defc = repo copy (SITE_SPLIT_OK); calibration on the old source-image split: 14 site tags and 53 neighbouring site pairs across splits → fails, as expected.
Test set: 1,603 patches, 245 priority (fsg, fse, fss).

- E4' MobileNetV3-Small, site split: test accuracy **75.88 ± 2.10 %** (seeds 75.36 / 75.42 / 76.86). Source-image split (nb01): 82.81 ± 2.76 %.
- Triage (baseline, INT8, clean): recall@20 **92.79 ± 2.93 %** (source-image split, nb04: 96.8 ± 1.5). Budget for 90 % recall: 0.170–0.187 across models/seeds.
- Phase D scenarios (accuracy loss in points vs same model without flips, mean ± 95 % CI over 3 seeds × 200 trials; recall@20 %):

| model | format | scenario | loss ± CI | recall@20 | R5 | R3 |
|---|---|---|---|---|---|---|
| baseline | fp32_clip | quiet_max_1d | 0.06 ± 0.05 | 93.45 | pass | pass |
| baseline | fp32_clip | quiet_min_1d | 0.06 ± 0.17 | 93.49 | pass | pass |
| baseline | fp32_clip | storm_day_1h | 0.03 ± 0.16 | 93.48 | pass | pass |
| baseline | fp32_clip | storm_peak_1h | 0.25 ± 0.08 | 93.37 | pass | pass |
| baseline | fp32_clip | storm_day_12h | 1.06 ± 0.15 | 92.62 | fail | pass |
| baseline | fp32_clip | storm_day_24h | 2.04 ± 0.79 | 91.75 | fail | pass |
| baseline | int8 | quiet_max_1d | 0.01 ± 0.15 | 92.80 | pass | pass |
| baseline | int8 | quiet_min_1d | 0.06 ± 0.30 | 92.81 | pass | pass |
| baseline | int8 | storm_day_1h | 0.09 ± 0.24 | 92.77 | pass | pass |
| baseline | int8 | storm_peak_1h | 0.47 ± 0.47 | 92.42 | pass | pass |
| baseline | int8 | storm_day_12h | 1.47 ± 0.94 | 91.63 | fail | pass |
| baseline | int8 | storm_day_24h | 2.20 ± 1.89 | 90.94 | fail | pass |
| recipe | fp32_clip | quiet_max_1d | 0.09 ± 0.19 | 92.72 | pass | pass |
| recipe | fp32_clip | quiet_min_1d | 0.08 ± 0.35 | 92.70 | pass | pass |
| recipe | fp32_clip | storm_day_1h | 0.06 ± 0.36 | 92.69 | pass | pass |
| recipe | fp32_clip | storm_peak_1h | 0.29 ± 0.63 | 92.50 | pass | pass |
| recipe | fp32_clip | storm_day_12h | 1.20 ± 1.47 | 91.76 | fail | pass |
| recipe | fp32_clip | storm_day_24h | 2.32 ± 1.06 | 90.84 | fail | pass |
| recipe | int8 | quiet_max_1d | 0.01 ± 0.10 | 92.79 | pass | pass |
| recipe | int8 | quiet_min_1d | 0.02 ± 0.07 | 92.80 | pass | pass |
| recipe | int8 | storm_day_1h | 0.07 ± 0.33 | 92.78 | pass | pass |
| recipe | int8 | storm_peak_1h | 0.41 ± 0.18 | 92.48 | pass | pass |
| recipe | int8 | storm_day_12h | 1.28 ± 1.05 | 91.67 | fail | pass |
| recipe | int8 | storm_day_24h | 2.13 ± 0.84 | 90.78 | fail | pass |

Reading: the site-level leak inflated E4 accuracy by about 7 points (82.8 → 75.9; different test sets, so the difference is indicative). Triage still passes R3 (≥ 80 %) with a margin; the R5 pattern is unchanged (pass with daily scrub in quiet conditions and hourly in a storm; fail with 12 h / 24 h).
