# Which images should a Mars orbiter send home first? A 1.5 MB triage network, a data leak, and radiation

**Draft v0.1 — 23 Nov 2026.** Axel Philippe. Not yet independently reviewed. Every number below names the evidence file it comes from (`docs/evidence/`), as required by R7.

## Summary

A Mars orbiter captures far more images than its radio link can send. We trained a small convolutional network (MobileNetV3-Small, 1.53 MB of INT8 weights) to classify 15 Martian landforms on the public DoMars16k dataset, and used its output to order the downlink queue so that slope landforms (gullies, slope streaks, mass wasting) are sent first.

Four findings:

1. **The published benchmark leaks.** Every test patch of DoMars16k comes from a large CTX image that also supplies training patches; 195 test patches even overlap a training patch. Re-splitting by source image lowers the reference DenseNet-161 from 93.8 % to 84.3 % (−9.5 points).
2. **A tiny model is enough.** On the leak-free split, MobileNetV3-Small reaches 82.8 ± 2.8 % accuracy, within the uncertainty of DenseNet-161, with 17 times less memory.
3. **The triage works.** With 20 % of images downlinked, 96.8 ± 1.5 % of slope landforms are sent, against 20 % for a random order.
4. **Radiation tolerance depends on number format and memory scrubbing, not on fault-aware training.** Raw FP32 weights collapse after a handful of bit-flips; INT8 or range-clipped weights lose ≤ 1 point at quiet-Sun upset rates with daily scrubbing, and during the worst recorded solar storm only if memory is scrubbed every hour. Training with injected flips gave no measurable gain over the same extra training without flips.

## 1. Problem

The HiRISE camera on Mars Reconnaissance Orbiter can produce up to 28 Gb for one image in about 6 seconds, while MRO returned about 100 Tb in its first four years (McEwen et al., JGR 2007; NASA JPL 2010). The radio delay of several minutes rules out choosing images from Earth in real time. An on-board model that ranks images by scientific value would let the most useful ones reach Earth first.

Such a model must also survive radiation. Mars has no global magnetic field: galactic cosmic rays and solar particles flip bits in memory, including the bits that store the network's weights.

**Question:** can a network small enough for an orbiter computer rank images so that priority landforms are downlinked first, and keep doing so under realistic Mars-orbit bit-flip rates?

## 2. Requirements

| ID | Requirement | Threshold | Result |
| --- | --- | --- | --- |
| R1 | Reproduce the published result on the original split | DenseNet-161 within ±3 pts of 93.62 % | **Pass**: 93.80 ± 1.41 % |
| R2 | No train/test leakage | 0 shared source CTX images | Original split **fails** (all 1,614 test patches); our split passes |
| R3 | Triage beats a random order | recall of priority landforms ≥ 0.8 at a 20 % budget | **Pass**: 0.968 ± 0.015 |
| R4 | Fits an on-board budget | ≤ 5 MB INT8 weights | **Pass**: 1.53 MB |
| R5 | Radiation robustness | ≤ 1 pt accuracy loss at the Mars-orbit upset rate over one scrub interval | **Conditional** (see §6) |
| R6 | Reproducibility | a fresh run reproduces headline numbers within their CI | **Pass**: E4 retrained in five separate Kaggle runs gave the same per-seed accuracies |
| R7 | Traceability | every number names its source or artifact | this report |

Thresholds for R3, R4 and R5 are our own choices (hypotheses), fixed before measuring and not changed afterwards.

## 3. Data and the leak

DoMars16k (Wilhelm et al., Remote Sensing 2020, doi:10.3390/rs12233981; CC BY 4.0) contains 16,150 greyscale patches of 200 × 200 pixels cut from 163 CTX images, labelled into 15 landform classes. The authors split train, validation and test **per patch**.

Because neighbouring patches of one CTX image share lighting, terrain and noise, a per-patch split lets the model see the "same place" in training and test. We checked this from the file names, which encode the source CTX product and the patch centre (`src/check_leakage.py`):

- 1,614 of 1,614 original test patches share their source CTX image with training patches;
- 195 overlap a training patch spatially (evidence: `leakage_original_split.json`).

We re-split by source image (`src/make_group_split.py`; one CTX image goes entirely to train, validation or test), checked by an independent script that correctly rejects the original split (`src/verify_split.py`, `leakage_group_split_seed0.json`). The public Mars-Bench benchmark (NeurIPS 2025) keeps the original split.

## 4. Models (phase B)

Authors' protocol: input resized to 224, ImageNet normalisation, no augmentation, SGD lr 0.01 momentum 0.9, batch 64, 30 epochs, best validation checkpoint. Three seeds per setting; 95 % confidence intervals are Student-t over seeds (n = 3) and do not include test-set sampling error (about ±1.8 pts binomial at n ≈ 1,620).

| Run | Model | Split | Test accuracy | INT8 size |
| --- | --- | --- | --- | --- |
| E1 | DenseNet-161 | original (leaky) | 93.80 ± 1.41 % | 26.5 MB |
| E2 | DenseNet-161 | by source image | 84.29 ± 1.84 % | 26.5 MB |
| E3 | ResNet-18 | by source image | 83.32 ± 2.20 % | 11.2 MB |
| E4 | MobileNetV3-Small | by source image | 82.81 ± 2.76 % | 1.53 MB |

Source: `kaggle_nb01_v1_results.md`. The leak inflates the reference by 9.5 points. On the honest split, the 17× smaller E4 is within the uncertainty of DenseNet-161, so E4 is the flight model for the rest of the study.

## 5. Triage rule (phase C)

**Rule.** For each image, the score is the sum of the predicted probabilities of the priority classes. Images are downlinked in decreasing score order. Recall at budget *b* is the share of true priority images inside the first *b* % of the queue; a random order gives *b*.

**Priority classes.** Gullies (`fsg`), slope streaks (`fse`) and mass wasting (`fss`): the paper's "slope feature landforms", chosen because they record processes that are still active. Code-to-name mapping from the dataset's `mapping.json` on Hugging Face (gremlin97/domars16k); to be cross-checked against Table 2 of the paper before publication. They are 285 of the 1,621 test patches (17.6 %).

| Budget | 5 % | 10 % | 20 % | 30 % | 50 % |
| --- | --- | --- | --- | --- | --- |
| Model order | 28.4 % | 56.7 % | **96.8 %** | 99.5 % | 100 % |
| Best possible | 28.4 % | 56.8 % | 100 % | 100 % | 100 % |
| Random order | 5 % | 10 % | 20 % | 30 % | 50 % |

Source: `kaggle_nb04_v1_results.md`. At 5 % and 10 % the queue contains only priority images. About 16 % of the downlink is enough to deliver 90 % of them (seed 0).

A first run used gullies, mass wasting and channels by mistake (we believed `fss` meant slope streaks); it gave 91.5 ± 2.4 % at 20 % (`kaggle_nb02_v1_results.md`). The classes were then chosen on scientific grounds, not on this result.

## 6. Radiation (phases C and D)

### 6.1 Fault model

A trial copies the weights of every convolution and linear layer, stores them in a number format, flips each stored bit independently with probability *p* (the bit error rate accumulated over one scrub interval), runs the whole test set, and restores the weights. Biases and batch-norm parameters are not attacked. Formats:

- **FP32**: 32-bit floats as trained.
- **FP32 clipped**: after flips, each tensor is clamped to its clean minimum and maximum (NaN set to 0).
- **INT8**: per-tensor symmetric quantisation to integers in [−127, 127].

`src/faults.py`. One trial = one random draw; we report means over trials and seeds.

### 6.2 What breaks, and why

| Bit error rate | Flips (FP32 / INT8) | FP32 | FP32 clipped | INT8 |
| --- | --- | --- | --- | --- |
| 0 | 0 | 82.8 % | 82.8 % | 82.5 % |
| 1e-7 | 5 / 1.3 | 78.1 % | 82.8 % | 82.6 % |
| 1e-6 | 49 / 12 | 41.2 % | 82.7 % | 82.5 % |
| 1e-5 | 486 / 121 | 0.2 % | 82.1 % | 81.2 % |
| 1e-4 | 4,856 / 1,217 | 0 % | 72.7 % | 72.3 % |

E4, 3 seeds × 100 trials (`kaggle_nb02_v1_results.md`). In FP32, one flip in a high exponent bit multiplies a weight by up to 2^128; the activation overflows and the output becomes NaN, so a single flip can kill the model. In INT8, the worst flip (the sign bit) changes a weight by 128 quantisation steps, still inside the tensor's range. Clipping gives FP32 the same bounded damage.

### 6.3 Fault-aware training does not help

We fine-tuned E4 for 10 epochs with INT8 weights and flips injected at *p* = 1e-4 in every forward pass. It gained 2.5 points at *p* = 1e-4, but it had also trained 10 epochs longer. A control with the same 10 epochs and INT8 weights but no flips, trained in the same run:

| INT8, *p* = 1e-4 | Baseline | Control (no flips) | Fault-aware |
| --- | --- | --- | --- |
| Accuracy | 70.8 ± 1.2 % | 73.1 ± 2.6 % | 73.3 ± 1.3 % |
| Fault-aware − control, per seed | | | −0.6 / +0.6 / +0.4 pts |

Source: `kaggle_nb05_v1_results.md`. The gain comes from the extra epochs with INT8 weights; the flips add nothing measurable (the sign changes across seeds, and the same holds for clipped FP32). We keep the extra INT8 epochs as the "recipe" and report fault-aware training as tested without effect.

### 6.4 Mars-orbit upset rate

No per-bit upset rate at Mars is published. We built a range in two steps:

1. Cosmic-ray error counts on Mars Express and Rosetta change by only 4.7 ± 0.8 % per astronomical unit, and Mars Express counts 1.9 memory errors per day at solar minimum and 0.8 at solar maximum (Knutsen et al., A&A 2021). Mars orbit is therefore close to interplanetary space for this purpose. The paper does not give the memory size, so no per-bit rate.
2. SOHO's 2 Gbit DRAM recorder at the L1 point counted 0.5 to 1.3 upsets per minute in normal conditions, and 33 per minute on average over the worst storm day, 14 July 2000 (arXiv:1505.07952). We converted to upsets per bit and per day: count × minutes ÷ 2^31.

| Scenario | Scrub interval | Bit error rate |
| --- | --- | --- |
| Quiet Sun, solar maximum | 24 h | 3.4e-7 |
| Quiet Sun, solar minimum | 24 h | 8.7e-7 |
| Worst storm day | 1 h | 9.2e-7 |
| Worst storm, peak hour (80/min) | 1 h | 2.2e-6 |
| Worst storm day | 12 h | 1.1e-5 |
| Worst storm day | 24 h | 2.2e-5 |

**Limits.** SOHO's memory dates from the 1990s; modern parts can be 10–100 times more or less sensitive. In low Mars orbit the planet hides part of the sky, so these rates are probably an upper bound (inferred, not measured).

### 6.5 Measurement campaign (phase D)

Accuracy loss in points against the same model and format without flips, 3 seeds × 200 trials, mean ± 95 % CI. R5 passes when the upper end of the interval is ≤ 1 point.

| Scenario | Baseline INT8 | Baseline FP32 clipped | Recipe INT8 | Recipe FP32 clipped |
| --- | --- | --- | --- | --- |
| Quiet, solar max, 24 h | −0.03 ± 0.08 ✔ | 0.06 ± 0.04 ✔ | −0.04 ± 0.04 ✔ | 0.02 ± 0.07 ✔ |
| Quiet, solar min, 24 h | 0.01 ± 0.15 ✔ | 0.08 ± 0.10 ✔ | −0.07 ± 0.13 ✔ | 0.03 ± 0.15 ✔ |
| Storm day, 1 h | 0.07 ± 0.42 ✔ | 0.10 ± 0.06 ✔ | −0.02 ± 0.10 ✔ | 0.03 ± 0.08 ✔ |
| Storm peak hour, 1 h | 0.61 ± 0.24 ✔ | 0.22 ± 0.11 ✔ | 0.33 ± 0.44 ✔ | 0.13 ± 0.06 ✔ |
| Storm day, 12 h | 1.68 ± 0.98 ✖ | 1.04 ± 0.29 ✖ | 1.04 ± 1.43 ✖ | 1.02 ± 0.79 ✖ |
| Storm day, 24 h | 2.43 ± 1.31 ✖ | 2.09 ± 0.44 ✖ | 1.74 ± 1.47 ✖ | 1.94 ± 0.55 ✖ |

Source: `kaggle_nb06_v1_results.md`. Triage recall at 20 % stays between 95.6 % and 97.0 % in every scenario: ranking survives damage that already costs accuracy, because it only needs to recognise "a slope", not the exact class.

**R5 verdict.** As a condition: R5 holds with daily memory scrubbing in quiet conditions and hourly scrubbing during the worst recorded storm. As the requirement was written (one scrub interval, any condition): R5 **fails** during a storm with 12 h or 24 h scrubbing, by 1.0 to 2.4 points. Intervals between 1 h and 12 h were not measured.

## 7. Demonstration (phase E)

A private web page replays 300 held-out test patches (44 slope landforms) through the flight model (recipe, seed 0, INT8) under five scenarios, one seeded trial each, with an adjustable downlink budget (`demo/`, data `docs/evidence/demo_v1.json`). It is a replay of real images and real model outputs, not a mock-up; single trials move by a few points, so the campaign figures above are the reference.

## 8. Limitations

- **Test set reuse.** The leak-free test set was used in phase C to choose the recipe; no fresh hold-out remained for phase D. The recipe's advantage is small and within noise, so the effect on the headline numbers is likely small, but they are not on strictly unseen data.
- **Upset rates** are a sourced range from 1990s DRAM at L1, not a measurement in Mars orbit.
- **Fault model**: independent single-bit flips in weights only; no multi-bit upsets, no activations, no control logic, no real flight hardware.
- **Three seeds**: intervals are wide (Student-t with 2 degrees of freedom).
- **Class codes** for the priority set come from a third-party mapping file; Table 2 of the paper must be checked before publication.
- **Scope**: CTX patches only; no HiRISE full resolution, no change detection over time.

## 9. Reproducibility

All runs were executed on Kaggle (GPU T4 × 2, Python 3.13.16, torch 2.11.0+cu130), from notebooks in `notebooks/`; each evidence file names its Kaggle kernel and version. E4 trained in five independent runs (notebooks 01, 02, 04, 05, 06) gave identical per-seed accuracies (84.08 / 82.29 / 82.05 %). Data: Zenodo record 4291940 (md5 checked in the notebooks). Leak-free split md5: 7f132a537d31c456c9b75cae6fc8fd22.

## References

- Wilhelm, T. et al. (2020). DoMars16k: A Diverse Dataset for Weakly Supervised Geomorphologic Analysis on Mars. *Remote Sensing* 12(23), 3981. doi:10.3390/rs12233981. Data: Zenodo 4291940, CC BY 4.0.
- McEwen, A. S. et al. (2007). Mars Reconnaissance Orbiter's High Resolution Imaging Science Experiment (HiRISE). *JGR Planets*.
- Knutsen et al. (2021). EDAC counts on Mars Express and Rosetta. *Astronomy & Astrophysics*. doi:10.1051/0004-6361/202040767. [exact title and authors to verify]
- Solar and galactic cosmic rays observed by SOHO. arXiv:1505.07952. [authors to verify]
- Howard, A. et al. (2019). Searching for MobileNetV3. *ICCV*.
- NASA (2016). *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev2.
