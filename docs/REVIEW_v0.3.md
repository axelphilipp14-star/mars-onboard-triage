# Independent review of docs/REPORT.md (draft v0.3) and the rebuilt demo

Reviewer: independent agent, 2026-11-26. I did not see the work being produced. Scope: `docs/REPORT.md` v0.3, `README.md`, `docs/00_CADRAGE.md` (R1–R7, W-01, W-02), `docs/REVIEW_v0.2.md`, `docs/REVIEW_v0.2_STATUS.md`, every file in `docs/evidence/` (including `kaggle_nb10_v1_results.md` and `demo_site.json`), `demo/template.html`, `demo/build.py`, `src/demo_export.py`. Line numbers refer to the files as committed at `18658b0`. No web check this time: the one fetch I tried (arXiv:1505.07952) was not approved, so literature claims are checked only against `literature_sources.md`. Nothing was edited except this file.

## Recomputed and found correct

These are not repeated in the findings.
- **Headline numbers come from the site split.** E4′ 75.88 ± 2.10 (nb09b L8), recall@20 92.79 ± 2.93 (nb09b L9), 245 / 1,603 priority (15.3 %, `site_test_reuse.json`). The old-split numbers (E1–E4, §6.2, §6.3, the priority-set history) are labelled "source-image split".
- **R6.** The nb10 means sit inside the nb09b intervals: 75.98 is in [73.78, 77.98], and 90.48 is in [89.86, 95.72]. The two INT8 upper bounds at the peak hour are 0.30 + 0.76 = 1.06 and 0.47 + 0.66 = 1.13. The nb09b values are 0.94 and 0.59. Clipped FP32 at the peak hour: 0.33 and 0.92 in nb09b, 0.32 and 0.54 in nb10, so "≤ 0.92" is correct. I recounted the verdicts: 22 of 24 match.
- **Budget for 90 % recall in nb10.** The baseline values 16.6 / 19.2 / 19.3 give "16.6 to 19.3 %", which is correct.
- **Per-class accuracy.** fse 27.2 (n = 49), fsg 66.7, fss 71.8 (nb10 L51). These match §5.
- **Older numbers.** All §6.2, §6.3 and §6.4 values, the R4 estimate (1,517,192 + 16,039 × 4 ≈ 1.58 MB) and the binomial figures (±2.1 and ±3.2 pts) still match their evidence.
- **Demo data.** `demo_site.json` md5 = `6a23c28f4c389e43e4380266cea0db93`, the same as nb10 L58. I recomputed the scenario figures from the image records, sorting stably as the page's JavaScript does. They match the stored values: INT8 accuracy 75.0–75.3 %, recall@20 = 100 % in all four INT8 scenarios, FP32 storm 1 h accuracy 0 % and recall@20 25 %.
- **Expected flips in the demo.** At 1,517,192 weights the expected counts are 10.6 (quiet), 11.2 (storm 1 h), 269 (storm 24 h) and 44.8 (FP32). The single draws are 5, 7, 261 and 41, all plausible.
- **Lede "never used for training".** This is true for the site-split model: the 300 demo patches are all site-test. Of the 300 patches, 166 were in train, 113 in val and 21 in test of the old source-image split. W-02 bans only "held-out" and "unseen", and neither word appears in the report, README or template.

## Findings

### Blocking (3)

| # | Location | Problem | Evidence |
| --- | --- | --- | --- |
| B1 | REPORT L176 (Sensitivity: "between 2.2e-6 (all pass) and 1.1e-5 (all fail)", "2.6 times … 6.7 times"); README L21 ("8-bit integer or clipped weights hold … holds for parts up to ~2.6× as sensitive"); 00_CADRAGE L48 (W-01: "any claim for memory parts more than ~2.6× as sensitive") | The 2.6× / 6.7× margins rest on INT8 passing at 2.2e-6. In the rerun it does not. For INT8 the highest rate that passed in both runs is 9.22e-7 (storm day, 1 h). That is only **1.06×** the solar-minimum rate and 2.75× the solar-maximum rate. The 2.6× claim now holds for clipped FP32 only. The README row states it for "8-bit integer or clipped weights", and W-01 uses it as the boundary of what the waiver allows. "All pass" at 2.2e-6 is false for nb10. | nb10 L31, L43: INT8 storm_peak_1h fails, upper bounds 1.06 and 1.13. 9.22e-7 / 8.72e-7 = 1.06 *(computed)*. REPORT L171 already says the INT8 crossing "lies close to the peak-hour rate", which contradicts L176. |
| B2 | `demo/template.html` L79 (big "of priority landforms sent" figure), L146 (footer); `demo_site.json` `meta.note` | **The page invites a viewer to take 100 % as the result.** Every INT8 scenario shows recall@20 = 100 %, including "Same day, scrubbed once a day" (storm 24 h). That scenario also shows **no accuracy loss** (75.0 %, the same as clean), but it is the scenario where R5 fails. The page never shows the campaign recall (90.5 % in nb10, 92.8 % in nb09b). The only caveat is "A single trial on 300 images moves by a few points either way". That blames trial noise, but the clean scenario has no randomness and is also at 100 %. The real cause is the sample. It has 40 / 300 priority patches (13.3 % against 15.3 % in the full test set), so 60 slots for 40 patches (1.5×), against 321 for 245 (1.31×) in the full test set. The footer also quotes nb09b means ("≤ 0.5 pt", "1.3–2.2 pts") while the data come from nb10, where the INT8 peak hour fails and the 12 h / 24 h INT8 means are 0.79–1.79. PROGRESS L28 says "this sample is easier than average, do not quote it as a result", but the page does not say so. | `demo_site.json`: 40 priority patches; recall 20 = 1.0 in the 4 INT8 scenarios; storm_24h acc 0.750. nb10 L14, L31–33, L43–45. template L146. |
| B3 | REPORT §7 L182–184; README L3; `REVIEW_v0.2_STATUS.md` #3 | **The report describes the old demo.** §7 says the page uses `demo_v1.json`, has 44 slope landforms, "still uses the source-image split model … from notebook 06", and that the rebuild "is part of notebook 10". Since 26/11 the demo runs on `demo_site.json`: site split, nb10, 40 priority patches. The README still lists "rebuilding the demo" as open, and the status file still has #3 as "Waiting". So the review v0.2 blocking item #3 is not closed. The data were rebuilt, but the report and the status file do not describe the result, and B2 is open. | PROGRESS L28; commit `c320e51`; `demo_site.json` meta (40 priority, site-level wording) and `demo_v1.json` meta (44 priority, "leak-free split"). |

### Should fix (9)

| # | Location | Problem | Evidence |
| --- | --- | --- | --- |
| S1 | REPORT L15 ("losses of 1.1 to 2.3 points"), L174 ("At 12 h, every point estimate is above 1 point … At 24 h, 3 of the 4 lower bounds are above 1"), L175 ("recall … between 90.8 % and 93.5 % in every scenario"), L178 ("losses of 1.1 to 2.3 points (0.06 to 1.32 above)"); README L22; 00_CADRAGE L48 (W-01 "1.06–2.32 pts (mean)") | These statements are true of nb09b only, but they are now written as the general result, after the rerun paragraph. In nb10, three of the four 12 h point estimates are below 1 (0.86, 0.79, 0.64). Two of the four 24 h lower bounds are above 1 (1.46 and 1.83; the others are −0.16 and 0.76). Recall ranges from 89.34 to 92.71. Across both runs, the 12 h / 24 h losses span 0.64–2.42, not 1.1–2.3. The verdicts do not change, because they rest on the upper bounds. The wording does. | nb10 L26–27, L32–33, L38–39, L44–45 (losses); nb10 L22–45 (recall column). |
| S2 | REPORT L34 (R5 "Pass: … storm day + hourly scrub"); 00_CADRAGE L27; README L22 ("≤ 1 point lost with hourly scrubbing", evidence column cites nb09b only) | Neither the R5 row nor the README row says that INT8 failed at the storm peak hour with hourly scrubbing in nb10. In the README this reads as "the worst day is fine with hourly scrubbing". Only the day-average rate passes for INT8 in both runs. | nb10 L31, L43 |
| S3 | REPORT L171 ("three of the eight point estimates fall below 1 point in the rerun") | Each run has four 12 h cells, so this should be "three of the four". The evidence file also contradicts itself at nb10 L47: it says "two point estimates are now below 1" and then lists three. | nb10 L26, L32, L38, L44, L47 |
| S4 | REPORT L14 (Summary 2); README L20 | The headline "92.8 ± 2.9 %" has two caveats in the body that the Summary and README do not give. (a) One of the three priority classes, slope streaks (49 of the 245 priority patches), is classified correctly only 27 % of the time, and recall per priority class was not measured (§5 L83). (b) The rerun gave 90.5 ± 5.6 %. Two of its three seeds (88.98 and 89.39) fall below the lower end of the 09b interval (89.86), so the ±2.9 understates the spread between runs. R6 passes on means, as written, but a reader of the Summary only sees the tighter interval. A side note: the demo sample anecdotally supports the inferred claim in L83. Only 2 of its 10 slope streaks are classified as `fse`, yet all 40 priority patches are in the top 20 %. That is one seed and n = 10, so it can be cited only as an anecdote. | nb10 L14, L51, L53; `demo_site.json` |
| S5 | README L21; `REVIEW_v0.2_STATUS.md` #9 ("Summary 3 and README carry the SOHO/1990s and no-EDAC caveats") | The README row has the SOHO / L1 caveat but no no-EDAC caveat. The status file marks #9 as fixed, but it is fixed only in the report. | README L21; REPORT L15 has the caveat |
| S6 | README L3 (status), L36–42 (reproduce table), L50 ("only includes 300 downscaled test patches") | (a) Notebook 10 is not listed, though it is the R6 evidence and the source of the demo data. (b) The `08` row still says the demo data "needs notebook 06 output". (c) The repository now holds two demo data files with 598 distinct patches (2 overlap), not 300. | `docs/evidence/demo_v1.json` and `demo_site.json` (300 each, 2 shared files) |
| S7 | `docs/evidence/demo_v1.json` meta (`data: "… leak-free split (one CTX source image per split)"`); `demo_site.json` `meta.model` and `src/demo_export.py` L3, L99 ("E4 + 10 epochs") | Old-split wording is left over. `demo_v1.json` still says "leak-free", and the page builds from it if someone passes it to `build.py`. The site-split model is E4′ (REPORT §4), but the footer the viewer sees says "E4 + 10 epochs". | files as cited |
| S8 | Demo FP32 scenario ("Same storm, hourly scrub, unprotected FP32 weights"); template L146 | The page shows accuracy 0 % (297 / 300 outputs NaN) and recall 25 %. Three caveats are missing. (a) No campaign figure exists for unprotected FP32 on the site split. On the source-image split the mean at 1e-6 (about 49 flips) was 41.2 %, so this one trial is far from typical. (b) With 297 scores tied at −1, the page's stable sort keeps capture order, so the 25 % reflects sample order, not the model. REPORT §7 notes the tie bias, but the page does not. (c) A viewer cannot tell this apart from a measured result. | `demo_site.json` fp32_storm_1h; nb02 L11; template L120 |
| S9 | `REVIEW_v0.2_STATUS.md` (whole file); 00_CADRAGE L29 (R7) | The status file has not been updated since nb10 or since the demo rebuild: #3 is still "Waiting", and #9 is wrong (S5). R7 in 00_CADRAGE still has no verdict ("Inspection before publishing"), while the report says "Pass (pending re-review)". The v0.2 review flagged this mismatch, and it is still there. | as cited |

### Nits (9)

| # | Location | Problem | Evidence |
| --- | --- | --- | --- |
| N1 | REPORT L200 | "notebooks 04 and 09b record only 'latest environment'": the nb04 evidence records no environment at all. "the demo export (notebook 08) ran on CPU" is no longer the current demo, which comes from nb10 on GPU. | nb04 L3; nb10 L3, L5 |
| N2 | REPORT L15, L154, L191; 00_CADRAGE L42, L48 | "1990s" and "DRAM" for SOHO's recorder are not recorded in `literature_sources.md`, which has only "solid-state recorder: 2 Gbit" (L9). I could not re-check them online. | `literature_sources.md` L9 |
| N3 | REPORT L216 (NASA reference) | 400.2 million km ÷ c = 22.25 min, not 22.4. The body ("about 3 to 22 minutes") is fine. | *(computed)* |
| N4 | 00_CADRAGE L26, L41, L43 | "Alsat-1 in-orbit observations (IEEE)" (≈ 1e-6 /bit/day) has no author, year or DOI. Neither it nor arXiv 2603.20174 (16–64 MB) is in `literature_sources.md`. Neither number is used in the report. | `literature_sources.md` |
| N5 | `demo/template.html` L109 | For a label that contains a comma, the sub-line shows the text after the comma, and "INT8 weights" is dropped. So none of the four INT8 chips says INT8, while the FP32 chip does. | `demo_site.json` labels |
| N6 | `docs/PROGRESS.md` L26 | The v0.3 entry is stamped 15:00, but it fixes the review stamped 15:40 (L25). | PROGRESS L25–26 |
| N7 | README L33 ("environment **latest**") | nb10 ran on Python 3.10.12 / torch 2.0.0 and nb01 on 3.13.16 / 2.11. The per-seed values differ between environments (R6 "not bit-identical"), and "latest" gives no fixed environment to reproduce. | nb10 L5 |
| N8 | README L42 | "≈ 5 min" for nb08 still has no evidence file (carried over from v0.2 #23). The other times match the logged run times (13,011 s, 2,264 s, 4,655 s, 4,915 s, 5,255 s). | evidence headers |
| N9 | REPORT L3 | "Not yet re-reviewed": update it after this review. | — |

## Status of the v0.2 items

- **Confirmed fixed in the report:** #1 (R6 rerun), #2 (a)–(e), #4–#8, #10–#23. #7 and #8 were fixed against nb09b but are now partly overtaken by nb10 (S1, B1).
- **Not fixed as claimed:** #9 (README lacks the no-EDAC caveat, S5).
- **The 3 items that waited on nb10:**
  - **#1 closed.** R6 passes on its stated criterion. The INT8 peak-hour flip is reported.
  - **#2 closed.** The environment and run time are logged, and R7 "pass pending re-review" is acceptable apart from N2 and N4.
  - **#3 not closed.** The data were rebuilt, but the report and the status file do not describe it (B3), and the page misleads (B2, S7, S8).

## R1–R7 consistency with nb10

| Requirement | Consistent with nb10? |
| --- | --- |
| R1–R4 | Unchanged and consistent. |
| R5 | "Fail as written" plus W-01 is still the right verdict. W-01's "Achieved" correctly reports the peak-hour flip, but its loss range is nb09b-only (S1), and its "~2.6×" boundary does not hold for INT8 (B1). |
| R6 | Pass, consistent. The 09b interval is narrower than the spread between runs (S4). |
| R7 | Pass is defensible for the report once N2 is recorded. 00_CADRAGE still has no verdict (S9). |

## Verdict

**Not publishable as v0.3; close.** Every measured number I checked traces to its evidence file. All are site-split where they should be, and there are no transcription errors. What remains:
- one claim the rerun broke: the INT8 sensitivity margin (B1);
- one deliverable that shows a lucky sample as if it were the result (B2);
- a stale demo section (B3);
- several sentences that still describe nb09b alone (S1–S4).

Counts: blocking 3, should fix 9, nits 9.
