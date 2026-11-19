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
| R1 | Baseline reproduces the published DoMars16k test accuracy | within ±3 pts of the paper's value | TBD (paper value to fetch) | Test, 3 seeds, 95% CI |
| R2 | No leakage between train and test | 0 source CTX images shared between splits | H | Inspection script on file names / metadata |
| R3 | Triage beats a random downlink order | at a 20 % downlink budget, recall of priority classes ≥ 0.8 (random ≈ 0.2) | H | Analysis on held-out test set, 3 seeds |
| R4 | Model fits an on-board budget | ≤ 5 MB of weights (INT8) | H (source a real on-board memory budget) | Inspection |
| R5 | Radiation robustness | ≤ 1 pt accuracy loss at the sourced Mars-orbit upset rate over one scrub interval | TBD (rate to source) | Test, ≥ 60 trials, 95% CI |
| R6 | Reproducibility | a fresh Kaggle run reproduces headline numbers within their CI | — | Demonstration |
| R7 | Traceability | every published number names its source or the artifact that produced it | — | Inspection before publishing |

Rules: a threshold is never lowered silently. If a requirement cannot be met, we either measure the ceiling or write a dated waiver (target, achieved, why we proceed, what it invalidates).

## Sources vs hypotheses
| Item | Value | Type | Source / note |
| --- | --- | --- | --- |
| DoMars16k size | 16,150 samples, 15 classes, 200×200 px (~1.2 km), CTX ~6 m/px, 70/20/10 split | S | Wilhelm et al., Remote Sensing 2020, doi:10.3390/rs12233981; Zenodo 4291940 |
| HiRISE capture vs downlink | up to 28 Gb per image in ~6 s; MRO returned 100 Tb in its first 4 years | S | McEwen et al. (JGR 2007); NASA JPL (2010) |
| LEO commercial memory upset rate | ~1e-6 upsets/bit/day | S | Alsat-1 in-orbit observations (IEEE) |
| Mars-orbit upset rate | TBD | TBD | to source (phase A) |
| On-board memory budget | TBD | TBD | to source, e.g. Φ-sat-1 (Myriad 2) |
| Priority classes | TBD (candidates: gullies, slope streaks, channels) | H | justify from planetary-science literature |

## Phases and gates
| Phase | Content | Gate |
| --- | --- | --- |
| A | Framing | every requirement numbered, verifiable, sourced or labelled H |
| B | Data + baseline | R1 and R2 pass |
| C | Triage + robustness, one difficulty at a time | each step at threshold, or closed by a written waiver |
| D | Measurement campaign | R3–R5 measured on unseen data with CI and evidence |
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
