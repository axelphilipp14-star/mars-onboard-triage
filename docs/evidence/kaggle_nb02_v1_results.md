# Notebook 02, Kaggle version 1 — results (transcribed from the run log)

Source: Kaggle kernel `axelphilippe/notebook43979fa605`, version 1 ("Phase C triage + radiation"), GPU T4 x2, Python 3.13.16, torch 2.11.0+cu130. "Successfully ran in 4307.3s", exit codes [0, 0]. Raw output `results_phase_c.zip` (34,994,646 bytes) stays in that version's Output. Transcribed 2026-11-21 16:35 Paris.

- C1/R6: E4 retrained 82.81 ± 2.76 % — per-seed test_acc identical to nb01 (0.840839, 0.822949, 0.820481).
- C2/R3: priority = fsg,fss,fsf (H). n_priority_test = 320 / 1621. Clean recall@5/10/20/30/50 (baseline fp32): 0.252 / 0.492 / 0.915 / 0.989 / 1.000. recall@20 = 91.46 ± 2.37. Budget for 90 % recall: 0.189 / 0.197 / 0.193 (seeds 0–2).
- C3/C4: accuracy % (mean of 3 seeds, ±95 % CI, 100 trials per seed per point):

| tag | format | 0 | 1e-8 | 1e-7 | 1e-6 | 1e-5 | 1e-4 | 1e-3 |
|---|---|---|---|---|---|---|---|---|
| baseline | fp32 | 82.83 | 82.13 | 78.12 | 41.19 | 0.21 | 0.00 | 0.00 |
| baseline | fp32_clip | 82.83 | 82.83 | 82.82 | 82.65 | 82.07 | 72.66 | 13.58 |
| baseline | int8 | 82.54 | 82.54 | 82.55 | 82.45 | 81.18 | 72.29 ± 2.40 | 10.62 |
| fat | fp32 | 82.97 | 82.27 | 78.29 | 41.66 | 0.25 | 0.00 | 0.00 |
| fat | fp32_clip | 82.97 | 82.97 | 82.99 | 82.89 | 82.34 | 73.59 | 14.71 |
| fat | int8 | 83.30 | 83.30 | 83.30 | 83.17 | 82.20 | 74.75 ± 1.93 | 11.62 |

Confound: FAT = 10 extra epochs + flips; no "10 extra epochs without flips" control yet.
