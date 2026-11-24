# Status of the review findings (REVIEW_v0.1.md) in report v0.2

24/11/2026. **Fixed** = changed in v0.2. **Open** = still to do before publication. Numbers refer to the table in `REVIEW_v0.1.md`.

## Blocking (6)

| # | Status | What was done |
| --- | --- | --- |
| 1 | Fixed, except the item in #3 | Header rewritten. Literature numbers listed in `evidence/literature_sources.md`; weight and flip counts in `evidence/fault_model_counts.md` (flip counts now labelled *expected*, not measured); split checks and test-set reuse in `evidence/site_split_check.json`, `old_split_site_check.json`, `site_test_reuse.json`. R7 verdict: "not yet met". Removed: "five independent runs", "160 shared CTX", NaN-count claims. |
| 2 | Fixed | Site-level split (AN-002), rerun nb09b; all headline numbers moved to it; R2 tightened and passes. DenseNet-161 not rerun (stated). |
| 3 | **Open** | Class codes `fsg`/`fse`/`fss` still from the HF mapping file. To check against Table 2 of Wilhelm et al. 2020 (Axel's task 3), with quote and page in `evidence/`. |
| 4 | Fixed | 80/min sourced (Curdt & Fleck 2015, §2.1). Both references completed. Knutsen DOI corrected (202140767). |
| 5 | Fixed | R5 = "Fail as written" + conditions; waiver W-01 written in `00_CADRAGE.md`. |
| 6 | Fixed | §2 now gives the dated history of what was fixed when; R3/R5 rows of `00_CADRAGE.md` updated. |

## Should fix (20)

| # | Status | Note |
| --- | --- | --- |
| 7 | Fixed | "lowers … we attribute most of it to the leak". |
| 8 | Fixed | "1.5 pts below, not resolved with 3 seeds"; "enough" removed. |
| 9 | Fixed | "17× fewer parameters"; R4 = estimate. |
| 10 | Partly | Prevalence (15.3 %) and curation stated in §5 and §8. Recall at budget = prevalence and precision **not measured** (needs a rerun or the raw output zip). |
| 11 | Fixed | Stated as an observation. |
| 12 | Fixed | INT8 bound corrected. |
| 13 | Fixed | Assumptions listed in §6.1. |
| 14 | Fixed | CI defined in §4, referred to in §6.5. |
| 15 | Partly | RNG note added. Monte Carlo SE per point not computed (needs raw outputs). |
| 16 | Partly | Wording, configuration, both confounds stated. Code fix (separate generators) and FP32 fine-tuning control **not done**. |
| 17 | Fixed | R6 = "Partial"; only documented runs cited. |
| 18 | Fixed | Every use of the old test set listed; overlap with the site test set measured (129 / 1,603); gate D "largely met". |
| 19 | Fixed | "worst day in SOHO's record"; 2–11 h not measured. |
| 20 | Fixed | Source quoted; solar-max assignment labelled inferred. |
| 21 | Fixed | "Upper bound" removed; R5 given as a sensitivity (2.6× / 6.7× pass, 13× / 33× fail). |
| 22 | Fixed | Labelled inferred, limited to GCR. |
| 23 | Partly | Demo FP32 bias footnoted. Code fix (random tie-break) **not done**. |
| 24 | Fixed | Cited Dundas et al. 2015, 2021; sensitivity to the priority set reported; "not on this result" removed. |
| 25 | Fixed | 28 Gb → McEwen 2007; 100 Tb → NASA JPL 2010 (in References). |
| 26 | Fixed | Mars-Bench reference added (venue checked). Split counts still from AN-001 only. |

## Nits (6)

27 removed (budget table dropped) · 28 fixed (expected values) · 29 fixed (configuration named) · 30 fixed (stated in §6.5) · 31 fixed (stated) · 32 fixed ("collapses at about 50 flips"; mechanism labelled inferred).

## Still open before publication

1. #3 class codes (blocking).
2. Rebuild the demo on the site split.
3. Code fixes #16 (generators) and #23 (tie-break), or keep them as stated limitations.
4. A second independent review of v0.2.
