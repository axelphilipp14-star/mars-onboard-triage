# mars-onboard-triage

**Status: work in progress, private until 10 Dec 2026.** An independent review (`docs/REVIEW_v0.1.md`) found a second possible leak (same Mars sites imaged twice, in train and test). Numbers below may still move; they will be updated after the site-level re-split.

## What this is

A Mars orbiter takes far more pictures than its radio can send home. This project asks two questions:

1. Can a neural network small enough to run on the orbiter (1.5 MB) choose which images to send first?
2. Does it keep working when space radiation flips bits in its memory?

We use DoMars16k, a public dataset of 16,150 Mars images (200 × 200 px patches from the CTX camera) labelled into 15 landform types. The images to send first are slope landforms that are still active today: gullies, slope streaks and mass wasting.

## What we found (so far)

| Finding | Number | Evidence |
| --- | --- | --- |
| The original train/test split leaks: every test patch comes from a large image also used for training | reference score drops from 93.8 % to 84.3 % once fixed | `docs/evidence/kaggle_nb01_v1_results.md` |
| A tiny model (MobileNetV3-Small) is within the uncertainty of one with 17× more parameters (DenseNet-161) | 82.8 ± 2.8 % vs 84.3 ± 1.8 % accuracy | same file |
| Sending images in the model's order instead of a random order | 96.8 % of slope landforms in the first 20 % sent (random: 20 %) | `docs/evidence/kaggle_nb04_v1_results.md` |
| Radiation: one bit-flip in a 32-bit float weight can break the model; 8-bit integer weights or clipped weights do not | ≤ 1 point lost at quiet-Sun rates with daily memory scrubbing | `docs/evidence/kaggle_nb02_v1_results.md`, `kaggle_nb06_v1_results.md` |
| Worst storm day in SOHO's record | ≤ 1 point lost only with hourly scrubbing; 1 to 2.4 points lost with 12 h or 24 h | `docs/evidence/kaggle_nb06_v1_results.md` |
| Training with injected bit-flips | no measurable gain over the same extra training without flips (3 seeds) | `docs/evidence/kaggle_nb05_v1_results.md` |

Full write-up (draft): [`docs/REPORT.md`](docs/REPORT.md).

## How to reproduce

Everything ran on Kaggle (free GPU T4 × 2). Each notebook downloads the data itself and checks it.

1. Open a notebook from `notebooks/` on Kaggle (File → Import Notebook).
2. Settings: Accelerator **GPU T4 x2**, Internet **on**, environment **latest**.
3. Save Version → Save & Run All.

| Notebook | What it does | GPU time |
| --- | --- | --- |
| `01_phase_b_baselines` | leak check, 4 models × 3 seeds | ≈ 3.5 h |
| `04_phase_c_triage_slope` | triage + bit-flip sweep | ≈ 40 min |
| `05_phase_c_fat_vs_control` | flip-aware training vs control | ≈ 80 min |
| `06_phase_d_campaign` | Mars-orbit radiation scenarios | ≈ 80 min |
| `08_phase_e_demo_export_cpu` | data for the replay demo (CPU, needs notebook 06 output) | ≈ 5 min |

Code: `src/` (split and leak checks, training, bit-flip injection). Method, requirements and sources: [`docs/00_CADRAGE.md`](docs/00_CADRAGE.md). Day-by-day log: [`docs/PROGRESS.md`](docs/PROGRESS.md).

## Data and licence

- **DoMars16k**: Wilhelm et al., *Remote Sensing* 2020, doi:10.3390/rs12233981. Data on Zenodo (record 4291940), licence **CC BY 4.0**. We do not redistribute the images; the notebooks download them.
- **Radiation rates**: SOHO memory upset counts (arXiv:1505.07952) and Mars Express / Rosetta error counts (Knutsen et al., *A&A* 2021). Per-bit rates are our own computation.

## Author

Axel Philippe, Caen, France. Built with Claude (Anthropic) as a learning project on AI for space.
