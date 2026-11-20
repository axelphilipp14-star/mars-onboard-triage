# Progress log

| Date-time (Paris) | Phase | Done | Evidence | Next |
| --- | --- | --- | --- | --- |
| 2026-11-20 00:10 | A | Repository created (private), structure, framing draft with 7 requirements | `docs/00_CADRAGE.md` | Fetch DoMars16k licence + published accuracy; check whether its split leaks source images; source Mars-orbit upset rate and an on-board memory budget |
| 2026-11-20 17:50 | A→B | Licence (CC BY 4.0), paper value (93.62 micro-F1), authors' protocol sourced. Leakage check: original split shares every test source image with train → AN-001. Leak-free group split built and verified (calibrated on the leaky split). Training script smoke-tested on CPU (learns: 67 % on 600 images). Kaggle notebook 01 written (E1–E4, 12 runs). | `docs/evidence/leakage_*.json`, `splits/group_split_seed0.csv`, `docs/anomalies/AN-001.md`, `notebooks/01_phase_b_baselines.ipynb` | Axel runs notebook 01 on Kaggle (T4 x2, internet on); then read E1 vs R1 and E1 vs E2 |
| 2026-11-20 17:40 | B | Notebook 01 launched on Kaggle (version 1, GPU T4 x2, internet on, latest container: Python 3.13, torch 2.11+cu130). Leakage numbers and group-split md5 reproduced identically on Kaggle. 12 training runs started. | Kaggle kernel `axelphilippe/notebook8c921dc061`, log at 99 s | Read `results/summary.csv`; check E1 vs R1, E1 vs E2; commit results to `docs/evidence/` before quoting any number |
