# Which images should a Mars orbiter send home first? A 1.5 MB triage network, two data leaks, and radiation

**Draft v0.4 — 26 Nov 2026.** Axel Philippe. v0.2: headline numbers moved to the site-level split (AN-002, notebook 09b) and fixes for review v0.1. v0.3: fixes for review v0.2 (`docs/REVIEW_v0.2.md`; status in `docs/REVIEW_v0.2_STATUS.md`) and the R6 reproduction run (notebook 10, `kaggle_nb10_v1_results.md`). v0.4: fixes for review v0.3 (`docs/REVIEW_v0.3.md`), demo rebuilt on the site split. Not yet re-reviewed.

**Traceability (R7).** Measured numbers name their file in `docs/evidence/`. Numbers from the literature are listed, with location in the source, in `docs/evidence/literature_sources.md`. Numbers we computed rather than measured are marked *(computed)*; statements we inferred are marked *(inferred)*.

## Summary

A Mars orbiter captures far more images than its radio link can send. We trained a small convolutional network (MobileNetV3-Small, 1.53 M parameters) to classify 15 Martian landforms on the public DoMars16k dataset, and used its output to order the downlink queue so that slope landforms (gullies, slope streaks, mass wasting) are sent first.

Four findings:

1. **The published benchmark leaks, twice.** Every DoMars16k test patch comes from a CTX image that also supplies training patches. Re-splitting by source image lowers DenseNet-161 from 93.8 % to 84.3 %. That split still leaked: the same places on Mars, probably imaged twice (same site tag), were in training and test. Re-splitting by site lowers MobileNetV3-Small from 82.8 % to 75.9 %; part of this drop may come from a harder test set rather than the leak.
2. **The triage beats a random order by a wide margin.** On the site-level test split (1,603 patches, 15.3 % slope landforms), sending the model's top 20 % delivers 92.8 ± 2.9 % of the slope landforms (rerun: 90.5 ± 5.6 %); a random order delivers 20 %. One of the three slope classes, slope streaks, is classified correctly only 27 % of the time; recall per slope class was not measured.
3. **Radiation tolerance depends on number format and memory scrubbing** (scrubbing = rewriting the weights from a protected copy). Raw FP32 weights collapse after about 50 bit-flips (source-image split). With INT8 or range-clipped weights, the loss stays ≤ 1 point at quiet-Sun upset rates with daily scrubbing, and on the worst day in SOHO's record (14 Jul 2000, day average) with hourly scrubbing. At that day's peak hour, INT8 sits at the edge of the threshold: it passed in one run and failed in the rerun. With 12 h or 24 h scrubbing on that day, the requirement fails (mean losses of 0.6 to 2.4 points across both runs, with upper bounds above 1). Intervals of 2 to 11 h were not measured. The rates are derived from SOHO's 1990s memory at L1, not measured in Mars orbit, and assume weights stored without error correction between scrubs.
4. **Fault-aware training showed no detectable effect** in the one configuration we tested; the gain we first saw was matched by the same extra INT8 epochs without flips.

## 1. Problem

The HiRISE camera on Mars Reconnaissance Orbiter can acquire up to 28 Gb in as little as 6 seconds (McEwen et al. 2007). MRO as a whole passed 100 Tb of returned data only at the end of its fourth year at Mars (NASA JPL 2010). The one-way radio delay of about 3 to 22 minutes (NASA, Mars Relay Network) rules out choosing images from Earth in real time. An on-board model that ranks images by scientific value would let the most useful ones reach Earth first.

Such a model must also survive radiation. Galactic cosmic rays and solar particles flip bits in memory, including the bits that store the network's weights.

**Question:** can a network small enough for an orbiter computer rank images so that priority landforms are downlinked first, and keep doing so under Mars-orbit bit-flip rates?

## 2. Requirements

| ID | Requirement | Threshold | Result |
| --- | --- | --- | --- |
| R1 | Reproduce the published result on the original split | DenseNet-161 within ±3 pts of 93.62 % | **Pass**: 93.80 ± 1.41 % (`kaggle_nb01_v1_results.md`) |
| R2 | No train/test leakage | 0 shared source CTX images (tightened on 23/11 to: 0 shared CTX images, 0 shared site tags, 0 neighbouring sites across splits) | **Pass** on the site split (`site_split_check.json`). Original split fails (1,614 of 1,614 test patches); source-image split fails the site check (14 shared site tags, 53 neighbouring pairs, `old_split_site_check.json`) |
| R3 | Triage beats a random order | recall of priority landforms ≥ 0.8 at a 20 % budget | **Pass**: 0.928 ± 0.029, site split, baseline INT8, no flips (`kaggle_nb09b_v1_results.md`) |
| R4 | Fits an on-board budget | ≤ 5 MB INT8 weights | **Pass (estimate)**: 1.53 MB at 1 byte per parameter; about 1.6 MB if biases and batch-norm stay FP32 as in the fault model; not a serialised file, activations not counted (`fault_model_counts.md`) |
| R5 | Radiation robustness | ≤ 1 pt accuracy loss at the Mars-orbit upset rate over one scrub interval | **Fail as written** (storm day, 12 h / 24 h scrub). **Pass**: quiet Sun + daily scrub; storm-day average + hourly scrub. Storm peak hour + hourly scrub: INT8 passed in 09b, failed in the rerun; clipped FP32 passed in both. Waiver W-01 (`00_CADRAGE.md`) |
| R6 | Reproducibility | a fresh run reproduces headline numbers within their CI | **Pass**: rerun of 09b (notebook 10, different software environment) gives E4' 75.98 ± 2.96 % and recall@20 90.48 ± 5.58 %, both inside the 09b intervals (`kaggle_nb10_v1_results.md`). Not bit-identical. Phase D verdicts reproduce in 22 of 24 cells; the 2 that flip are INT8 at the storm peak hour (§6.5) |
| R7 | Traceability | every number names its source or artifact | **Pass (pending re-review)**: measured numbers in `docs/evidence/`, literature in `literature_sources.md`, environment of the rerun logged. Notebooks 04 and 09b recorded no versions |

The method (numbered requirements, dated waivers, anomaly reports) follows the NASA Systems Engineering Handbook (NASA 2016). **When each threshold was fixed.** R1, R2, R3 (threshold 0.8 at 20 %) and R4 were written on 20 Nov, before any training. Two free parameters were chosen after seeing data:

- R3 priority classes: "TBD" until 21 Nov; first run with gullies, mass wasting and channels (91.5 %, nb02). The same day, after the first result was known: slope streaks (`fse`) added once we found we had misread `fss`, and channels (`fsf`) dropped by choice, to keep only the paper's slope group (96.8 %, nb04).
- R5: the Mars rate was sourced on 22 Nov, after the bit-flip sweep of 21 Nov (nb02). The scrub intervals (1, 12, 24 h) and the pass rule (upper end of the 95 % CI ≤ 1 pt) were first written in notebook 06 on 22 Nov.

No threshold was lowered. The site-split runs (nb09b, 23 Nov) used all these definitions unchanged.

## 3. Data and the two leaks

DoMars16k (Wilhelm et al. 2020, CC BY 4.0) contains 16,150 greyscale patches of 200 × 200 pixels cut from 163 CTX images, labelled into 15 landform classes. The authors split train, validation and test **per patch**. The Mars-Bench benchmark (Purohit et al. 2025) keeps that partition.

File names encode the source CTX product and the patch centre, so leaks can be checked (`src/check_leakage.py`).

**Leak 1: same image (AN-001).** All 1,614 original test patches share their source CTX image with training patches; 195 overlap a training patch on the ground (`leakage_original_split.json`). We re-split by source image (`src/make_group_split.py`), checked by a script that rejects the original split (`src/verify_split.py`).

**Leak 2: same place (AN-002, found by the independent review).** CTX images the same places more than once. In the source-image split, 10 of 24 test CTX images share their site tag (rounded centre latitude/longitude) with a training or validation image: 536 of 1,621 test patches, 114 of 285 priority patches. We cannot see image footprints, so "same place" is inferred from the rounded centre tag in the product name. We merged site tags within 3° of latitude and 1° of longitude into 79 site groups and assigned whole groups to one split (`src/make_site_split.py`, md5 `89d518e5…`). `src/verify_site_split.py` recomputes the sites from the file names, passes on the new split and fails on the old one.

The 3° / 1° window is our choice (H). Real image footprints were not checked; this would need the CTX footprints from PDS. With this window, the closest test and training sites are about 160 km apart *(computed from the tags)*. The site test set is small: 23 CTX images from 17 site groups, and its share of each class ranges from 4 % to 18 % instead of the 10 % target (`site_test_reuse.json`, `splits/site_split_seed0.csv`).

## 4. Models (phase B)

Models: DenseNet-161 (Huang et al. 2017), ResNet-18 (He et al. 2016), MobileNetV3-Small (Howard et al. 2019), all ImageNet-pretrained. Authors' protocol: input resized to 224, ImageNet normalisation, no augmentation, SGD lr 0.01 momentum 0.9, batch 64, 30 epochs, best validation checkpoint. Three seeds per setting. **Confidence intervals** in this report are 95 % Student-t over the 3 per-seed means (t = 4.30); when there are trials, they are averaged inside each seed first. They exclude test-sampling error (about ±2 pts binomial for accuracy at n ≈ 1,600, ±3.2 pts for recall on 245 priority patches *(computed)*) and Monte Carlo error. Patches cluster in 17 test sites, so even the binomial figures are optimistic.

| Run | Model | Split | Test accuracy | Parameters |
| --- | --- | --- | --- | --- |
| E1 | DenseNet-161 | original (leaky) | 93.80 ± 1.41 % | 26.5 M |
| E2 | DenseNet-161 | by source image | 84.29 ± 1.84 % | 26.5 M |
| E3 | ResNet-18 | by source image | 83.32 ± 2.20 % | 11.2 M |
| E4 | MobileNetV3-Small | by source image | 82.81 ± 2.76 % | 1.53 M |
| E4' | MobileNetV3-Small | **by site** | **75.88 ± 2.10 %** | 1.53 M |

Sources: `kaggle_nb01_v1_results.md` (E1–E4), `kaggle_nb09b_v1_results.md` (E4', seeds 75.36 / 75.42 / 76.86).

Re-splitting by source image lowers DenseNet-161 by 9.5 points; re-splitting by site lowers MobileNetV3-Small by another 6.9 points. We attribute most of each drop to the leak *(inferred, not tested)*, but each comparison also changes the test set (1,614 → 1,621 → 1,603 patches, different class mix) and the training set. **DenseNet-161 was not re-run on the site split** (the Kaggle GPU queue blocked it for more than 3 h), so the size of the second leak on the published reference is unknown.

On the source-image split, MobileNetV3-Small is 1.5 points below DenseNet-161 with 17× fewer parameters; DenseNet wins on 2 of 3 seeds, and 3 seeds cannot tell whether the gap is real. We chose MobileNetV3-Small as the flight model because it fits R4; DenseNet-161 (about 26.5 MB at 1 byte per parameter) does not.

## 5. Triage rule (phases C and D)

**Rule.** For each image, the score is the sum of the predicted probabilities of the priority classes. Images are downlinked in decreasing score order. Recall at budget *b* is the share of true priority images inside the first *b* % of the queue; a random order gives *b*.

**Priority classes.** Gullies (`fsg`), slope streaks (`fse`) and mass wasting (`fss`), the paper's slope landforms. HiRISE monitoring shows present-day activity in gullies and other slopes (Dundas et al. 2015; Dundas et al. 2021), which is why they are worth sending first. The codes were checked against Table 2 of Wilhelm et al. (read from the authors' repository) and by looking at random patches of each class (`class_codes_check.md`). Table 2 gives 1,074 and 1,073 samples for slope streaks and mass wasting; the archive holds 1,073 and 1,074. The images match the names, so we read this as a one-sample discrepancy in the table; both classes are in the priority set either way.

**Result on the site split** (`kaggle_nb09b_v1_results.md`, baseline INT8, no flips): 245 of 1,603 test patches are priority (15.3 %, `site_test_reuse.json`). At a 20 % budget, recall = **92.8 ± 2.9 %** (random: 20 %; best possible: 100 %, since 20 % > 15.3 %). With only 245 priority patches from a few sites, the binomial error alone is ±3.2 points; R3 passes with a margin of about 13 points. Reaching 90 % recall needs 17.0 to 18.7 % of the downlink (clean FP32 baseline, 3 seeds); 16.6 to 19.3 % in the rerun (`kaggle_nb10_v1_results.md`).

**Per-class accuracy** (rerun, `kaggle_nb10_v1_results.md`): slope streaks (`fse`), a priority class, are classified correctly only 27 % of the time (49 test patches from 4 sites); gullies 67 %, mass wasting 72 %. The triage score adds the three priority probabilities, so a slope streak taken for another slope landform still ranks high *(inferred; we did not measure recall per priority class)*.

**What this does and does not show.** The test patches are curated, labelled 200 × 200 px crops. We measured neither recall at a budget equal to the prevalence nor precision, and we did not test a raw image stream with unlabelled or mixed terrain.

**Sensitivity to the priority set** (source-image split): with gullies, mass wasting and channels, recall@20 % was 91.5 ± 2.4 % (nb02); with the final set, 96.8 ± 1.5 % (nb04).

## 6. Radiation (phases C and D)

### 6.1 Fault model

**Scrubbing** means rewriting the weights from a protected copy at a fixed interval; between two scrubs, upsets accumulate. A trial copies the weights of every convolution and linear layer (1,517,192 weights, `fault_model_counts.md`), stores them in a number format, flips each stored bit independently with probability *p* (the bit error rate accumulated over one scrub interval), runs the whole test set, and restores the weights. Formats:

- **FP32**: 32-bit floats as trained.
- **FP32 clipped**: after flips, each tensor is clamped to its clean minimum and maximum; NaN and ±inf are set to 0.
- **INT8**: per-tensor symmetric quantisation to integers in [−127, 127].

Assumptions (`src/faults.py`):
- INT8 is simulated: flipped integers are converted back to FP32 and inference runs in FP32, with inputs rounded to FP16.
- Biases, batch-norm parameters, activations, quantisation scales and the clip limits are assumed fault-free (protected memory).
- The weights are stored **without error-correcting code** (EDAC) between scrubs. SOHO's counts are upsets that its memory protection corrected; with per-word error correction plus scrubbing, the residual error rate would be far lower.
- Flips are independent single-bit upsets; no multi-bit upsets, no control logic. The code draws flip positions with replacement, so two flips in one weight count once (≈ 0.02 such collisions per INT8 trial at the highest R5 rate *(computed by the reviewer)*).

One trial is one random draw; we report means over trials, then over seeds.

### 6.2 What breaks, and why (source-image split)

| Bit error rate | Expected flips per trial, FP32 / INT8 *(computed)* | FP32 | FP32 clipped | INT8 |
| --- | --- | --- | --- | --- |
| 0 | 0 | 82.8 % | 82.8 % | 82.5 % |
| 1e-7 | 4.9 / 1.2 | 78.1 % | 82.8 % | 82.6 % |
| 1e-6 | 49 / 12 | 41.2 % | 82.7 % | 82.5 % |
| 1e-5 | 486 / 121 | 0.2 % | 82.1 % | 81.2 % |
| 1e-4 | 4,855 / 1,214 | 0 % | 72.7 % | 72.3 % |

E4, 3 seeds × 100 trials (`kaggle_nb02_v1_results.md`; flip counts from `fault_model_counts.md`). This sweep was run before the site split and was not repeated on it.

FP32 loses 4.7 points at about 5 flips and collapses to 41 % at about 50. A flip in a high exponent bit can multiply a weight by up to 2^128, which plausibly saturates the activations *(inferred: we logged NaN outputs but did not report them)*. In INT8, the worst flip (bit 7) moves a weight by 128 quantisation steps: the damage is bounded by about the tensor's largest absolute weight, but the new value can fall outside the tensor's clean minimum and maximum. Clipping to that range bounds FP32 damage more tightly.

Each trial draws from a random number stream. The same point (baseline INT8 at 1e-4) gives 72.3 % here and 70.8 % in nb05, where only the stream changed (`kaggle_nb05_v1_results.md`). Between these two runs the mean moved by 1.5 points, so values at 1e-4 carry Monte Carlo noise of that order; compare points only within one run.

### 6.3 Fault-aware training: no detectable effect (source-image split)

We fine-tuned E4 for 10 epochs with INT8 weights and flips injected at *p* = 1e-4 in every forward pass. It gained 2.5 points at *p* = 1e-4, but it had also trained 10 epochs longer. A control with the same 10 epochs and INT8 weights but no flips, in the same run (`kaggle_nb05_v1_results.md`):

| INT8, *p* = 1e-4 | Baseline | Control (no flips) | Fault-aware |
| --- | --- | --- | --- |
| Accuracy | 70.8 ± 1.2 % | 73.1 ± 2.6 % | 73.3 ± 1.3 % |
| Fault-aware − control, per seed | | | −0.6 / +0.6 / +0.4 pts |

The configuration we tested: training BER 1e-4, lr 0.001, 10 epochs, last epoch kept, straight-through estimator, evaluated at 1e-4 only, 3 seeds. With this spread, effects of about ±1.6 points cannot be excluded. Two confounds remain:
- In `src/fat.py` the flips and the data order share one random generator, so the two runs did not see the same batch order.
- There is no FP32 fine-tuning control, so we cannot say whether the gain of the control comes from the extra epochs or from training with INT8 weights.

We keep "10 extra epochs with INT8 weights, no flips" as the **recipe** and report fault-aware training as tested without detectable effect.

### 6.4 Mars-orbit upset rate

No per-bit upset rate at Mars is published. We built a range in two steps (sources and locations in `literature_sources.md`):

1. **Mars is close to interplanetary space for galactic cosmic rays.** Memory-error counts on Mars Express and Rosetta rise by only 4.7 ± 0.8 % per astronomical unit, and Mars Express counts 1.9 errors per day at solar minimum and 0.8 at solar maximum (Knutsen et al. 2021). We infer that, for galactic cosmic rays only, Mars orbit is close to interplanetary space *(inferred: this says nothing about solar particle events, albedo or planet shielding)*. The paper does not give the memory size, so it gives no per-bit rate.
2. **Per-bit rates from SOHO.** SOHO's 2 Gbit recorder at the L1 point counted 0.5 to 1.3 upsets per minute in normal conditions, rising towards 1.3 into solar minimum. On 14 July 2000, the strongest event SOHO recorded, it counted 80 per minute at peak and 33 per minute on average over the day (Curdt & Fleck 2015, preprint). We converted counts to upsets per bit: count per minute × minutes ÷ 2^31 *(computed; we took 2 Gbit = 2^31 bits; with 2 × 10^9 bits the rates are 7 % higher)*.

| Scenario | Count used | Scrub interval | Bit error rate *(computed)* |
| --- | --- | --- | --- |
| Quiet Sun, toward solar maximum *(inferred)* | 0.5/min | 24 h | 3.4e-7 |
| Quiet Sun, solar minimum | 1.3/min | 24 h | 8.7e-7 |
| Storm day, 14 Jul 2000 | 33/min | 1 h | 9.2e-7 |
| Storm peak hour, 14 Jul 2000 | 80/min | 1 h | 2.2e-6 |
| Storm day, 14 Jul 2000 | 33/min | 12 h | 1.1e-5 |
| Storm day, 14 Jul 2000 | 33/min | 24 h | 2.2e-5 |

**Limits.** SOHO's recorder dates from the 1990s; other memory parts can be more or less sensitive, by an amount we did not quantify. The source also says the solar-minimum rate rose to *over* 1.3 per minute, so our solar-minimum rate is a lower bound. In low Mars orbit the planet hides part of the sky from cosmic rays, which lowers the rate *(inferred, geometry only)*. Section 6.5 therefore gives the result as a sensitivity: at which bit error rate the loss crosses 1 point.

### 6.5 Measurement campaign (phase D, site split)

Accuracy loss in points against the same model without flips (FP32 clipped vs clean FP32; INT8 vs clean INT8, so the cost of quantisation itself is outside the 1-point budget). 3 seeds × 200 trials, mean ± 95 % CI as defined in §4. R5 passes when the upper end of the interval is ≤ 1 point.

| Scenario | Bit error rate | Baseline INT8 | Baseline FP32 clipped | Recipe INT8 | Recipe FP32 clipped |
| --- | --- | --- | --- | --- | --- |
| Quiet, toward solar max, 24 h | 3.4e-7 | 0.01 ± 0.15 ✔ | 0.06 ± 0.05 ✔ | 0.01 ± 0.10 ✔ | 0.09 ± 0.19 ✔ |
| Quiet, solar min, 24 h | 8.7e-7 | 0.06 ± 0.30 ✔ | 0.06 ± 0.17 ✔ | 0.02 ± 0.07 ✔ | 0.08 ± 0.35 ✔ |
| Storm day, 1 h | 9.2e-7 | 0.09 ± 0.24 ✔ | 0.03 ± 0.16 ✔ | 0.07 ± 0.33 ✔ | 0.06 ± 0.36 ✔ |
| Storm peak hour, 1 h | 2.2e-6 | 0.47 ± 0.47 ✔ | 0.25 ± 0.08 ✔ | 0.41 ± 0.18 ✔ | 0.29 ± 0.63 ✔ |
| Storm day, 12 h | 1.1e-5 | 1.47 ± 0.94 ✖ | 1.06 ± 0.15 ✖ | 1.28 ± 1.05 ✖ | 1.20 ± 1.47 ✖ |
| Storm day, 24 h | 2.2e-5 | 2.20 ± 1.89 ✖ | 2.04 ± 0.79 ✖ | 2.13 ± 0.84 ✖ | 2.32 ± 1.06 ✖ |

Source: `kaggle_nb09b_v1_results.md`. The same pattern held on the source-image split (`kaggle_nb06_v1_results.md`).

**Rerun (notebook 10, `kaggle_nb10_v1_results.md`).** The same 24 cells give the same verdict in 22 cases. The exceptions are INT8 at the storm peak hour: upper bounds 1.06 (baseline) and 1.13 (recipe), against 0.94 and 0.59 in notebook 09b. Clipped FP32 passes at the peak hour in both runs (upper bounds ≤ 0.92). At 12 h, three of the four point estimates fall below 1 point in the rerun (0.64 to 0.86); the verdict stays "fail". So the 1-point crossing for INT8 lies close to the peak-hour rate, not well above it.

**Reading.**
- In notebook 09b, at 12 h every point estimate is above 1 point (1.06 to 1.47), but no lower bound is; at 24 h, 3 of the 4 lower bounds are above 1 point. In the rerun, three of the four 12 h point estimates are below 1 (0.64 to 0.86) and 2 of the 4 lower bounds at 24 h are above 1. Every 12 h and 24 h cell fails in both runs on its upper bound.
- Triage recall at 20 % stays between 89.3 % and 93.5 % in every scenario across both runs, above the R3 threshold. Ranking appears to tolerate damage that already costs accuracy; we did not test why.
- **Sensitivity.** For clipped FP32, the 1-point crossing lies between 2.2e-6 (passes in both runs) and 1.1e-5 (all fail): the quiet-Sun scenarios stay measured passes for a memory up to 2.6 times more sensitive than SOHO's (solar minimum; an upper bound on the true margin, since the solar-minimum count is a floor) or 6.7 times (toward solar maximum). For INT8, 2.2e-6 passed in 09b and failed in the rerun; the highest rate that passed in both runs is 9.22e-7, only 1.06 times the solar-minimum rate (2.75 times toward solar maximum) *(computed)*. Failures were measured at 12.7 and 33 times; above that, failure assumes the loss keeps growing with the bit error rate *(inferred)*. Between these, we did not measure.

**R5 verdict.** As a condition, in both runs: with INT8 or clipped weights, R5 holds with daily scrubbing in quiet conditions and hourly scrubbing at the average rate of the worst day in SOHO's record. At that day's peak hour, only clipped FP32 passes in both runs; INT8 is borderline (pass, then fail). As the requirement was written (one scrub interval, any condition), R5 **fails** on that day with 12 h or 24 h scrubbing, with mean losses of 0.6 to 2.4 points across both runs and upper bounds above 1 in every such cell. Scrub intervals between 1 h and 12 h were not measured. The waiver (W-01, `docs/00_CADRAGE.md`) records why we proceed.

## 7. Demonstration (phase E)

A private web page replays 300 site-test patches (40 slope landforms) through the flight model (site split, recipe, seed 0, INT8, from notebook 10) under five scenarios, one seeded trial each, with an adjustable downlink budget (`demo/`, data `docs/evidence/demo_site.json`, md5 `6a23c28f…`). It replays real images and real model outputs; it is not a mock-up.

**The sample is easier than the full test set.** In every INT8 scenario the page shows 100 % of slope landforms in the first 20 %, against 90.5–92.8 % on the full test set. With 40 slope landforms in 300 patches, a 20 % budget gives 1.5 slots per slope landform, against 1.31 on the full test set. The storm day with daily scrubbing shows no accuracy loss, though the campaign measures 1.8–2.1 points for this model. The page states the campaign figure under each scenario. Its unprotected-FP32 scenario (297 of 300 outputs NaN) has no campaign on this split; with that many tied scores, its recall reflects capture order, not the model (`src/faults.py`, `triage_recall`). The first demo (`demo_v1.json`, source-image split) is superseded.

## 8. Limitations

- **Test-set reuse.** On the source-image split, the test set chose the flight model, the priority set, the recipe and the scrub scenarios. The site-split test set is mostly fresh: 1,474 of its 1,603 patches were never in that test set. The other 129 were, including 43 of the 245 priority patches (`site_test_reuse.json`). All choices were frozen before notebook 09b ran. The phase D gate ("measured on unseen data") is therefore **not met** as written; waiver W-02 (`00_CADRAGE.md`).
- **No DenseNet-161 on the site split.** The effect of leak 2 on the published reference is unknown.
- **Site window.** 3° latitude × 1° longitude is our choice; footprints were not checked.
- **Upset rates** are a sourced range from 1990s DRAM at L1, not a measurement in Mars orbit. The quiet-Sun solar-maximum count is our reading of the source.
- **Fault model**: see §6.1. Weights only, independent single-bit flips, INT8 simulated in FP32, no flight hardware.
- **Three seeds, one split draw**: intervals are wide (Student-t with 2 degrees of freedom), and they exclude test-sampling, site-to-site and Monte Carlo error.
- **Memory protection**: weights assumed stored without error correction between scrubs (§6.1).
- **Triage scope**: curated patches with 15.3 % priority prevalence; no precision, no raw image stream.
- **Scope**: CTX patches only; no full-resolution HiRISE, no change detection over time.

## 9. Reproducibility

All runs were executed on Kaggle from notebooks in `notebooks/`; each evidence file names its Kaggle kernel and version. GPU runs used T4 × 2; the demo export (notebook 08) ran on CPU. Python 3.13.16 and torch 2.11.0+cu130 are recorded for notebooks 01, 02, 05 and 06; notebooks 04 and 09b record only "latest environment". Documented reproductions:
- E4 on the source-image split gave identical per-seed accuracies in notebooks 01 and 02 (84.08 / 82.29 / 82.05 %). Notebooks 04 and 05 report the identical mean.
- The site split was rebuilt on Kaggle with the same md5 as the repository copy (`89d518e554e281e360e62b130571defc`).

Site split: notebook 10 reran notebook 09b in a different environment (Python 3.10.12, torch 2.0.0, 2 × T4) and reproduced E4' and recall@20 within the 09b intervals, with different per-seed values. Not reproduced: E1–E3, the source-image triage and fault figures. Data: Zenodo record 4291940, archive md5 checked in each notebook (`6457e1fa…`). Source-image split md5: `7f132a537d31c456c9b75cae6fc8fd22`.

## References

- Curdt, W., Fleck, B. (2015). Solar and Galactic Cosmic Rays observed by SOHO. arXiv:1505.07952 (preprint).
- Dundas, C. M., Diniega, S., McEwen, A. S. (2015). Long-term monitoring of martian gully formation and evolution with MRO/HiRISE. *Icarus* 251, 244–263. doi:10.1016/j.icarus.2014.05.013.
- Dundas, C. M. et al. (2021). Active Mars: A dynamic world. *JGR Planets* 126, e2021JE006876. doi:10.1029/2021JE006876.
- He, K. et al. (2016). Deep Residual Learning for Image Recognition. *CVPR*.
- Howard, A. et al. (2019). Searching for MobileNetV3. *ICCV*.
- Huang, G. et al. (2017). Densely Connected Convolutional Networks. *CVPR*.
- Knutsen, E. W., Witasse, O., Sanchez-Cano, B., Lester, M., Wimmer-Schweingruber, R. F., Denis, M., Godfrey, J., Johnstone, A. (2021). Galactic cosmic ray modulation at Mars and beyond measured with EDACs on Mars Express and Rosetta. *A&A* 650, A165. doi:10.1051/0004-6361/202140767.
- McEwen, A. S. et al. (2007). Mars Reconnaissance Orbiter's High Resolution Imaging Science Experiment (HiRISE). *JGR Planets* 112, E05S02. doi:10.1029/2005JE002605.
- NASA (n.d.). Mars Relay Network: Earth–Mars distance 54.6 to 400.2 million km, about 3 to 22.4 minutes light time. science.nasa.gov (Mars Relay Network page), accessed 24 Nov 2026.
- NASA JPL (2010). NASA Mars Orbiter Speeds Past Data Milestone. News release, March 2010. jpl.nasa.gov/news/nasa-mars-orbiter-speeds-past-data-milestone.
- NASA (2016). *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev2 (method for requirements, waivers and anomaly reports, `docs/00_CADRAGE.md`).
- Purohit, M. et al. (2025). Mars-Bench: A Benchmark for Evaluating Foundation Models for Mars Science Tasks. *NeurIPS 2025 Datasets and Benchmarks*. arXiv:2510.24010.
- Wilhelm, T. et al. (2020). DoMars16k: A Diverse Dataset for Weakly Supervised Geomorphologic Analysis on Mars. *Remote Sensing* 12(23), 3981. doi:10.3390/rs12233981. Data: Zenodo 4291940, CC BY 4.0. Table 2 read from github.com/thowilh/geomars, `images/classes.png`.
