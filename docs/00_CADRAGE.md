# 00 — Framing (Phase A)

Method: "long autonomous project" rules (phases A–F, numbered requirements with a verification method, one anomaly report per failure, timestamped log), inspired by the NASA Systems Engineering Handbook (NASA/SP-2016-6105 Rev2).

## Mission
A Mars orbiter captures far more images than it can downlink. Can a small on-board neural network rank images so the most valuable ones are sent first, and keep doing so under radiation-induced bit-flips?

## Deliverables (10 Dec 2026, English)
1. This repository: code, one-click reproducible notebook, raw results, README, a 4–6 page report.
2. One long YouTube video (10–15 min) + 3–5 shorts cut from it. Generated voice by default.
3. Extras: Hugging Face model + demo Space; note to the DoMars16k authors with our leakage check and results; Zenodo DOI; public Kaggle notebook.

## Scope
**In:** 15-class landform classifier on DoMars16k · triage rule + bandwidth saved · radiation robustness (INT8, weight range restriction, fault-aware training) · sourced Mars-orbit upset rate.
**Out (later list):** Moon / other bodies, real flight hardware, full-resolution HiRISE, activation range restriction (Ranger).

## Requirements

Status: **H** = hypothesis (value chosen by us, to be justified or revised in writing), **S** = sourced, **TBD** = to be measured/sourced in phase A.

| ID | Requirement | Threshold | Status | Verification |
| --- | --- | --- | --- | --- |
| R1 | Baseline reproduces the published DoMars16k result on the **original** split | DenseNet-161 pre-trained: test micro-F1 (= accuracy) within ±3 pts of **93.62 %** | S (paper value) / H (±3 window) | Test, 3 seeds, 95% CI (notebook 01, E1) — **PASS 20/11: 93.80 ± 1.41** |
| R2 | No leakage between train and test | 0 source CTX images shared between splits; **tightened 23/11 (AN-002)**: also 0 shared site tags and 0 neighbouring sites (|Δlat| ≤ 3°, |Δlon| ≤ 1°) across splits | H | `src/verify_split.py` — original split FAILS (AN-001); `src/verify_site_split.py` — source-image split FAILS (14 tags, 53 pairs), site split **PASSES 23/11** (`docs/evidence/site_split_check.json`) |
| R3 | Triage beats a random downlink order | at a 20 % downlink budget, recall of priority classes ≥ 0.8 (random ≈ 0.2) | H (threshold 20/11); priority set fixed 21/11 **after** the first result (see Priority classes) | Analysis on test split, 3 seeds — **PASS 23/11 (site split): 0.928 ± 0.029** |
| R4 | Model fits an on-board budget | ≤ 5 MB of weights (INT8) | H — context: CubeSat COTS computers have 16–64 MB of RAM (arXiv 2603.20174); DenseNet-161 (~26 MB INT8) does not fit | Inspection — **PASS 22/11: 1.53 MB (estimate, 1 byte/parameter)** |
| R5 | Radiation robustness | ≤ 1 pt accuracy loss at the sourced Mars-orbit upset rate over one scrub interval | S (rate, sourced 22/11) / H (scrub intervals 1/12/24 h and pass rule "upper end of 95 % CI ≤ 1 pt", first written in notebook 06 on 22/11, after the nb02 sweep of 21/11) | Test, 200 trials × 3 seeds, 95 % CI — **FAIL as written** (storm day, 12/24 h scrub); pass quiet + daily, storm + hourly → waiver W-01 |
| R6 | Reproducibility | a fresh Kaggle run reproduces headline numbers within their CI | — | Demonstration — **PASS 24/11**: notebook 10 reruns 09b, E4' and recall@20 inside 09b CI (`docs/evidence/kaggle_nb10_v1_results.md`) |
| R7 | Traceability | every published number names its source or the artifact that produced it | — | Inspection before publishing |

Rules: a threshold is never lowered silently. If a requirement cannot be met, we either measure the ceiling or write a dated waiver (target, achieved, why we proceed, what it invalidates).

## Sources vs hypotheses
| Item | Value | Type | Source / note |
| --- | --- | --- | --- |
| DoMars16k size | 16,150 samples from 163 CTX images, 15 classes, 200×200 px greyscale (~1.2 km), 70/20/10 split drawn per patch | S | Wilhelm et al., Remote Sensing 2020, doi:10.3390/rs12233981; Zenodo 4291940 (data.zip md5 6457e1fa…) |
| DoMars16k licence | CC BY 4.0 (data and paper) — redistribution and derived work allowed with attribution | S | Zenodo 4291940; Crossref metadata of the paper |
| Published best result | DenseNet-161 pre-trained on ImageNet: micro-F1 93.62, macro-F1 93.44 (test, 1,614 patches) | S | Paper Table 4, reproduced in `images/f1_table.png` of github.com/thowilh/geomars |
| Authors' protocol | resize 224, ImageNet norm, no augmentation, SGD 0.01 m 0.9, batch 64, 30 epochs, best-val checkpoint | S | github.com/thowilh/geomars `src/training.py` |
| HiRISE capture vs downlink | up to 28 Gb per image in ~6 s; MRO returned 100 Tb in its first 4 years | S | McEwen et al. (JGR 2007); NASA JPL (2010) |
| LEO commercial memory upset rate | ~1e-6 upsets/bit/day | S | Alsat-1 in-orbit observations (IEEE) |
| Mars-orbit upset rate | quiet 3.4e-7 – 8.7e-7 upsets/bit/day; worst SEP day (14 Jul 2000) ≈ 2.2e-5 | S (counts) / derived (per bit) | No per-bit value published at Mars. (1) GCR at Mars ≈ interplanetary: MEX/Rosetta EDAC radial gradient 4.7 ± 0.8 %/AU; MEX 1.9 counts/day at solar min, 0.8 at max (Knutsen et al., A&A 2021, 10.1051/0004-6361/202140767). (2) SOHO SSR at L1, 2 Gbit DRAM: 0.5–1.3 SEU/min quiet, 33/min daily mean on 14 Jul 2000 ("Solar and Galactic Cosmic Rays observed by SOHO", arXiv:1505.07952); per-bit = counts×1440/2^31 (our computation). Device-dependent (spread not quantified; the v0.2 figure "10–100×" had no source and was removed 24/11); the solar-min count is a floor ("over 1.3 cpm"); planet shadow lowers it in low Mars orbit (inferred, geometry only). Peak 80/min on 14 Jul 2000 (same source, §2.1). Sources checked 24/11: `docs/evidence/literature_sources.md`. |
| On-board memory budget | 16–64 MB RAM for COTS CubeSat computers (context, not a Mars orbiter value) | S (partial) | arXiv 2603.20174; Mars-orbiter value still to source |
| Priority classes | gullies `fsg`, slope streaks `fse`, mass wasting `fss` (fixed 21/11 after nb02; first set fsg, fss, fsf from a misread code) | H | present-day slope activity: Dundas et al. 2015, 2021 (`docs/evidence/literature_sources.md`); codes checked against Table 2 of Wilhelm et al. on 24/11 (`docs/evidence/class_codes_check.md`) |

## Waivers

**W-01 — R5 (24/11/2026).** Target: ≤ 1 pt accuracy loss over one scrub interval at the Mars-orbit upset rate, any condition. Achieved (site split, nb09b and rerun nb10): ≤ 1 pt (upper CI) in quiet Sun with 24 h scrubbing and at the day-average rate of the worst SOHO day (14 Jul 2000) with 1 h scrubbing, in both runs; at that day's peak hour INT8 passed in nb09b and failed in nb10 (upper 1.06 / 1.13), clipped FP32 passed in both; 0.64–2.42 pts (mean, both runs) with 12 h or 24 h scrubbing on that day, every cell failing on its upper bound; 2–11 h not measured. Why we proceed: the result is a usable design condition (scrub interval vs solar activity), and the failure is reported as such in the report and README. What it invalidates: any claim that the model meets R5 without a scrub schedule tied to solar activity; any claim for memory parts more sensitive than SOHO's without new measurements beyond ~2.6× for clipped FP32 and ~1.06× for INT8 (upper bounds on the true margin, since the solar-minimum count is a floor); any claim for weights held in memory with error correction (not modelled).

**W-02 — phase D gate (24/11/2026).** Target: R3–R5 measured on unseen data. Achieved: site-split test set, 1,474 of 1,603 patches never used for a choice; 129 (43 of 245 priority) were in the source-image test set that chose the flight model, the priority set, the recipe and the scrub scenarios (`docs/evidence/site_test_reuse.json`). All choices were frozen before notebook 09b. Why we proceed: no fresh hold-out remains without a new split; the reused share is 8 %. What it invalidates: calling the phase D numbers "held-out" or "unseen"; they are "test-split, mostly fresh".

## Phases and gates
| Phase | Content | Gate |
| --- | --- | --- |
| A | Framing | every requirement numbered, verifiable, sourced or labelled H |
| B | Data + baseline | R1 and R2 pass |
| C | Triage + robustness, one difficulty at a time | each step at threshold, or closed by a written waiver |
| D | Measurement campaign | R3–R5 measured on unseen data with CI and evidence — **not met (24/11)**: 129 of 1,603 site-test patches reused → waiver W-02 |
| E | Demo | replays real images, not a mock-up |
| F | Close-out | report, all anomalies analysed and classified, lessons |

## Schedule
- Week 1 (20–26 Nov): phase A closed, phase B (data, baseline, leakage hunt).
- Week 2 (27 Nov–3 Dec): phase C–D (triage, radiation, Mars upset rate).
- Week 3 (4–10 Dec): phase E–F, report, README, independent review, video, publication.

## Risks
| Risk | Mitigation (executable) |
| --- | --- |
| Kaggle cannot download DoMars16k | upload as a Kaggle dataset (one click by Axel) |
| Leakage inflates scores | split-by-source-image script, run before any training (R2) |
| Mars upset rate not found | publish a sourced range + sensitivity script over that range |
| Over-claiming | R7 check + independent review agent before publication |
