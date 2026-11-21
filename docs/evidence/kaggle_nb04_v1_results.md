# Notebook 04 (triage, priority = slope features), Kaggle version 1 — results

Source: Kaggle kernel `axelphilippe/notebookea5773e6ba`, version 1 ("Phase C triage slope features"), GPU T4 x2. "Successfully ran in 2264.3s". Transcribed 2026-11-21 18:50 Paris from the run log.
Priority = fsg, fse, fss (Gullies, Slope Streaks, Mass Wasting; code mapping: HF gremlin97/domars16k mapping.json). n_priority_test = 285 / 1621.

- C1/R6: E4 82.81 ± 2.76 % (identical to nb01/nb02).
- Clean recall@5/10/20/30/50 (fp32): 0.284 / 0.567 / 0.968 / 0.995 / 1.000 (int8: 0.284 / 0.567 / 0.970 / 0.993 / 1.000). recall@20 = 96.84 ± 1.51. Budget for 90 % recall ≈ 0.162 (seed 0).
- recall@20 % under flips (mean ± 95 % CI over 3 seeds, 100 trials each):

| BER | fp32 | fp32_clip | int8 |
|---|---|---|---|
| 0 | 96.84 ± 1.51 | 96.84 | 96.96 ± 2.66 |
| 1e-8 | 95.99 ± 2.70 | 96.84 ± 1.51 | 96.96 ± 2.66 |
| 1e-7 | 91.35 ± 6.97 | 96.84 ± 1.51 | 96.96 ± 2.65 |
| 1e-6 | 48.21 ± 13.31 | 96.75 ± 1.66 | 96.92 ± 2.63 |
| 1e-5 | 1.54 ± 0.68 | 96.43 ± 1.55 | 96.29 ± 1.87 |
| 1e-4 | 0.00 | 90.50 ± 2.49 | 90.76 ± 2.77 |
| 1e-3 | 0.00 | 33.70 ± 4.11 | 28.29 ± 1.94 |

Accuracy columns identical to nb02 v1 baseline (same model and trials; only the priority set changed).
