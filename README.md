# mars-onboard-triage

**Status: published 2 Dec 2026.** Numbers below use the site-level split (24 Nov). Three independent reviews done (latest: `docs/REVIEW_v0.3.md`); fixes in report v0.4. **Video walkthrough (10 min): https://youtu.be/ssa2I2WYtgk**

## What this is

A Mars orbiter takes far more pictures than its radio can send home. This project asks two questions:

1. Can a neural network small enough to run on the orbiter (about 1.5 MB of weights) choose which images to send first?
2. Does it keep working when space radiation flips bits in its memory?

We use DoMars16k, a public dataset of 16,150 Mars images (200 × 200 px patches from the CTX camera) labelled into 15 landform types. The images to send first are slope landforms, where HiRISE has seen present-day activity: gullies, slope streaks and mass wasting.

## What we found (so far)

| Finding | Number | Evidence |
| --- | --- | --- |
| The original train/test split leaks: every test patch comes from a large image also used for training (source-image split) | DenseNet-161 drops from 93.8 % to 84.3 % once images are kept apart | `docs/evidence/kaggle_nb01_v1_results.md` |
| A second leak: the same places on Mars, probably imaged twice, were in training and test (part of the drop may be a harder test set) | MobileNetV3-Small drops from 82.8 % to 75.9 % once sites are kept apart | `docs/evidence/kaggle_nb09b_v1_results.md` |
| Sending images in the model's order instead of a random order | 92.8 % of slope landforms in the first 20 % sent (rerun: 90.5 %; random: 20 %), on test patches where 15.3 % are slope landforms. Slope streaks, one of the three slope classes, are recognised only 27 % of the time | same file |
| Radiation: a few dozen bit-flips break 32-bit float weights (source-image split); 8-bit integer or clipped weights hold | ≤ 1 point lost at quiet-Sun rates with daily memory scrubbing (rates derived from SOHO's 1990s memory at L1, not measured at Mars; weights assumed stored without error correction; margin for more sensitive parts: ~2.6× for clipped weights, ~1.06× for 8-bit integer) | `docs/evidence/kaggle_nb02_v1_results.md`, `kaggle_nb09b_v1_results.md` |
| Worst day in SOHO's record (14 Jul 2000) | ≤ 1 point lost at the day's average rate with hourly scrubbing; at its peak hour 8-bit integer weights passed in one run and failed in the rerun; 0.6 to 2.4 points lost with 12 h or 24 h (requirement fails as written) | `docs/evidence/kaggle_nb09b_v1_results.md`, `kaggle_nb10_v1_results.md` |
| Training with injected bit-flips | no detectable gain over the same extra training without flips (one configuration, 3 seeds) | `docs/evidence/kaggle_nb05_v1_results.md` |

Full write-up (draft): [`docs/REPORT.md`](docs/REPORT.md).

## How to reproduce

Everything ran on Kaggle (free GPU T4 × 2). Each notebook downloads the data itself and checks it.

1. Open a notebook from `notebooks/` on Kaggle (File → Import Notebook).
2. Settings: Accelerator **GPU T4 x2**, Internet **on**, environment **latest**.
3. Save Version → Save & Run All.

| Notebook | What it does | GPU time (approx.) |
| --- | --- | --- |
| `01_phase_b_baselines` | leak check, 4 models × 3 seeds | ≈ 3.5 h |
| `04_phase_c_triage_slope` | triage + bit-flip sweep | ≈ 40 min |
| `05_phase_c_fat_vs_control` | flip-aware training vs control | ≈ 80 min |
| `06_phase_d_campaign` | Mars-orbit radiation scenarios (source-image split) | ≈ 80 min |
| `09b_an002_site_split_short` | site-level split: model, triage and radiation scenarios (headline numbers) | ≈ 1.5 h |
| `08_phase_e_demo_export_cpu` | data for the replay demo (CPU, needs notebook 06 output) | ≈ 5 min |

Code: `src/` (split and leak checks, training, bit-flip injection). Method, requirements and sources: [`docs/00_CADRAGE.md`](docs/00_CADRAGE.md). Day-by-day log: [`docs/PROGRESS.md`](docs/PROGRESS.md).

## Data and licence

- **DoMars16k**: Wilhelm et al., *Remote Sensing* 2020, doi:10.3390/rs12233981. Data on Zenodo (record 4291940), licence **CC BY 4.0**. The notebooks download the images. The repository only includes 300 downscaled test patches (96 × 96 px) inside the demo data, under CC BY 4.0 with attribution.
- **Radiation rates**: SOHO memory upset counts (arXiv:1505.07952) and Mars Express / Rosetta error counts (Knutsen et al., *A&A* 2021). Per-bit rates are our own computation. All literature numbers: `docs/evidence/literature_sources.md`.

## Author

Axel Philippe, Caen, France. Built with Claude (Anthropic) as a learning project on AI for space.
