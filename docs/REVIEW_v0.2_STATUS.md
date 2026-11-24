# Status of the review findings (REVIEW_v0.2.md) in report v0.3

24/11/2026. **Fixed** = changed in v0.3. **Waiting** = needs notebook 10 (Kaggle `notebookef61938627` version 2, launched 24/11 ~14:40).

| # | Status | What was done |
| --- | --- | --- |
| 1 | Waiting | R6 = "Pending"; fresh run of 09b launched (notebook 10). If it reproduces within CI → Pass; else Fail + waiver. |
| 2 | Fixed / waiting | (a) "10 to 100×" removed (no source found); (b) radio delay sourced (NASA Mars Relay Network); (c) Monte Carlo noise stated as the measured 1.5-pt move between two runs; (d) §9 states only recorded versions; notebook 10 logs versions and GPU; (e) budget label fixed. R7 = "Pending" until notebook 10 evidence is in. |
| 3 | Waiting | Demo wording fixed in `demo/template.html` and `src/demo_export.py`; site-split export is part of notebook 10; then rebuild with `demo/build.py`. |
| 4 | Fixed | "probably imaged twice (same site tag)"; attribution marked inferred; small test set (23 CTX, 17 sites, class shares 4–18 %) stated. Per-class accuracy comes from notebook 10. |
| 5 | Fixed | Recall binomial ±3.2 pts; clustering in 17 sites stated; intervals called optimistic. |
| 6 | Fixed | `fse` added after the misread; `fsf` dropped by choice. |
| 7 | Fixed | 12 h reading and the "fails by" arithmetic corrected. |
| 8 | Fixed | 2.6× called an upper bound; failures "measured at 12.7× and 33×", monotonicity inferred; W-01 updated. |
| 9 | Fixed | Summary 3 and README carry the SOHO/1990s and no-EDAC caveats. |
| 10 | Fixed | Gate D "not met" + waiver W-02. |
| 11 | Fixed | "clean FP32 baseline, 3 seeds". Notebook 10 also prints the recipe values. |
| 12 | Fixed | README: image redistribution stated; source-image rows labelled. |
| 13 | Fixed | Scrubbing defined; no-EDAC assumption in §6.1, Summary and §8. |
| 14 | Fixed | Mars-Bench Table 1 recorded as checked. |
| 15 | Fixed | With-replacement draw stated as an approximation. |
| 16 | Fixed | "can be biased". |
| 17 | Fixed | He, Howard, Huang cited in §4; NASA 2016 in §2. |
| 18 | Fixed | ≈ 1.6 MB with FP32 biases/BN. |
| 19 | Fixed | "(source-image split)". |
| 20 | Fixed | Recall binomial marked computed. |
| 21 | Fixed | "matched by the same extra INT8 epochs without flips". |
| 22 | Fixed | v0.1 status line aligned. |
| 23 | Fixed | README column labelled "approx."; notebook 10 logs its own run time. |

Positive note added to §3: closest test–train sites ≈ 160 km apart.
