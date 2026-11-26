# Independent fact-check of `docs/VIDEO_SCRIPT.md` (v1)

Reviewer: independent agent, 2026-11-26. I did not see the script being written. Checked against `docs/REPORT.md` v0.4, `docs/00_CADRAGE.md`, `docs/REVIEW_v0.3.md` and `docs/evidence/` (literature_sources, nb01, nb02, nb04, nb05, nb06, nb09b, nb10, fault_model_counts, site_test_reuse, leakage_*.json, demo_site.json). Line numbers refer to the files as committed at HEAD on 26/11. Only the Narration column is fact-checked, plus on-screen text where it states a result. Style and pacing are not judged.

Web checks (approved): Crossref metadata for doi:10.3390/rs12233981 (author affiliations), and a news article on SOHO (theregister.com, 3 Dec 2024: launch, position, extension). The ESA SOHO page could not be fetched.

## Checked and correct

These are not repeated in the findings.

| Seq | Narration claim | Evidence |
| --- | --- | --- |
| 1 | 28 Gb, 100 Tb in first four years, 3–22 min one way | `literature_sources.md` L7, L8, L19 |
| 2 | 16,150 images, 163 CTX images, 15 classes | `literature_sources.md` L14; `leakage_original_split.json` L2, L8 |
| 2 | about 1.5 million weights, about 1.5 MB at 8 bits | `fault_model_counts.md` L5–6 (1,533,231 parameters; 1,517,192 attacked weights) |
| 2 | TU Dortmund, Germany | Correct: all seven authors are at the Image Analysis Group, TU Dortmund University (Crossref record of doi:10.3390/rs12233981). Not yet in `literature_sources.md` (see N3). |
| 2 | Score = how likely the image is one of the three classes; highest first | REPORT §5 L77 (sum of the three priority probabilities) |
| 3 | DenseNet-161 93.8 %, paper 93.6 % | `kaggle_nb01_v1_results.md` L33 (93.80 ± 1.41); `literature_sources.md` L14 (micro-F1 93.62). Calling it a percentage of images right is fine: for single-label classification, micro-F1 equals accuracy (`00_CADRAGE.md` L43). |
| 3 | All 1,614 test images share a source picture with training | `leakage_original_split.json` L19 |
| 3 | 93.8 → 84.3 (DenseNet-161, source-image split) | `kaggle_nb01_v1_results.md` L33–34 |
| 3 | Second leak found by an independent reviewer | REPORT §3 L53 (AN-002) |
| 3 | Small model 82.8 → 75.9 | `kaggle_nb01_v1_results.md` L36; `kaggle_nb09b_v1_results.md` L8 |
| 4 | About three out of four right | nb09b L8 (75.88); nb10 L13 (75.98) |
| 4 | About 15 % slopes in the test set | `site_test_reuse.json` L2–4 (245 / 1,603 = 15.3 %) |
| 4 | Random order gives 20 % | REPORT §5 L77 (random gives *b*) |
| 4 | 92.8 %, rerun 90.5 % | nb09b L9; nb10 L14 |
| 4 | 17 to 19 % of the downlink for 90 % recall | nb09b L9 (0.170–0.187); nb10 L16 gives 16.6–19.3 %, so "about 17 to 19 %" is fair |
| 4 | Slope streaks 27 % | nb10 L51, L53 (27.2 %, n = 49, 4 site groups) |
| 5 | Exponent-bit flip makes a weight astronomically large (× 2^128 on screen) | REPORT §6.2 L119 |
| 5 | INT8 bounds the worst flip; clipping to the normal range | REPORT §6.1 L95–97, §6.2 L119 |
| 5 | No usable per-bit rate measured at Mars | REPORT §6.4 L140 |
| 5 | 14 Jul 2000, up to 80 flips a minute at the peak | `literature_sources.md` L11 |
| 5 | Quiet + daily scrub passes; storm day + hourly scrub passes; INT8 at the peak hour passed once, failed once | nb09b L20–35; nb10 L28–31, L40–43 |
| 5 | Up to about 2.5 points mean loss at 12 h / 24 h | nb10 L27 (2.42, the largest mean in either run) |
| 6 | Almost no margin for the 8-bit model | `00_CADRAGE.md` W-01 L68 (1.06×); REPORT §6.5 L176 |
| 6 | 23 big pictures from 17 places | `site_test_reuse.json` L15–16 |
| 6 | Same place guessed from file-name coordinates; 2–11 h not tested | REPORT §3 L53–55; §6.5 L178 |

No transcription errors were found. Every measured number in the narration matches its evidence file.

## Blocking (3)

### B1 — Seq 6, L107: SOHO is not "near the Sun"

- **Sentence:** "One: the radiation rates come from SOHO's memory from the 1990s, near the Sun, not around Mars."
- **Problem:** SOHO sits at L1, about 1.5 million km from Earth toward the Sun. That is about Earth's own distance from the Sun (1 AU), not "near the Sun". A space-radiation engineer would correct this publicly. It also changes the meaning: "near the Sun" suggests the rates are worst-case high, so that Mars, farther out, would be safer. The report makes no such claim. It says the rates come from L1, and it notes that particle storms at Mars are not covered by the cosmic-ray argument (REPORT §6.4 L142).
- **Evidence:** REPORT L15, L143 ("SOHO's 2 Gbit recorder at the L1 point"), L191. The Register, 3 Dec 2024: SOHO sits at L1, "about 1.5 million kilometers from the Earth in the direction of the Sun".
- **Suggested replacement:** "One: the radiation rates come from SOHO, a spacecraft near Earth, not from a spacecraft around Mars. Its memory chips date from the 1990s. A newer chip could be more or less sensitive."

### B2 — Seq 3, L63 and Seq 7, L120 (on-screen "93.8 → 84.3 → 75.9"): two models chained as one

- **Sentences:** L63 "I grouped the images by location and split again. My small model went from 82.8 to 75.9 %." Seq 7 on screen: "93.8 → 84.3 → 75.9". Also plan row 3, L12.
- **Problem:** The first drop is DenseNet-161 (26.5 M parameters). The second is MobileNetV3-Small. DenseNet-161 was never run on the site split, so how much the second leak costs the published model is unknown. The closing visual chains three numbers as if one model fell from 93.8 to 75.9. A viewer will take away "the published 93.8 % is really about 76 %". The project did not measure that, and an ML reviewer would call it wrong. L63 says "my small model", but it never says that the big model was not re-tested. The switch of model also goes by in one word.
- **Evidence:** REPORT §4 L61–67, L71 ("DenseNet-161 was not re-run on the site split … the size of the second leak on the published reference is unknown"), §8 L189; nb09b L3.
- **Suggested replacement (L63):** "I grouped the images by location and split again. I could only re-test my small model this time, not the big one. It went from 82.8 to 75.9 %." **Seq 7 on screen:** "Big model: 93.8 → 84.3 · Small model: 82.8 → 75.9", or the two leaks without numbers.

### B3 — Seq 4, L79: "The sorting still works" for slope streaks was not measured

- **Sentence:** "The sorting still works, probably because when it gets a streak wrong, it mistakes it for another slope, so the score stays high. I didn't measure that directly. So treat it as a guess."
- **Problem:** The sentence flags the *mechanism* as a guess but states the *outcome* as fact. Recall for slope streaks alone was never measured. Only overall recall was measured. Streaks are 49 of the 245 slope images (20 %). An overall recall of 90.5 % is compatible with streak recall as low as about 52 % (if the other two classes were at 100 %: (0.905 × 245 − 196) / 49 ≈ 0.52 *(computed)*). For 92.8 %, as low as about 64 %. So "nine slope images out of ten" could hide a class where only half get through. The only support is the demo anecdote (one seed, 10 streaks), which REVIEW_v0.3 S4 limits to an anecdote.
- **Evidence:** REPORT §5 L83 ("*inferred; we did not measure recall per priority class*"), Summary L14; nb10 L51; `site_test_reuse.json` L3.
- **Suggested replacement:** "Overall, the sorting still gets nine slope images in ten through. But I didn't check how many of the streaks themselves make it. My guess is that when the model gets a streak wrong, it calls it another kind of slope, so its score stays high. That's a guess, not a measurement."

## Should fix (14)

### S1 — Seq 1, L24 and Seq 2, L41: the 28 Gb camera is HiRISE, the dataset is CTX

- **Sentences:** L24 "One camera on NASA's Mars Reconnaissance Orbiter can collect up to 28 gigabits in about six seconds." L41 "… cut from 163 larger pictures taken by an orbiter camera called CTX."
- **Problem:** The 28 Gb figure is for HiRISE. The dataset, the model and every result are on CTX, a different and wider camera on the same orbiter. Because the first camera is not named, a viewer assumes the model sorts the images of the 28 Gb camera. The report scopes this out explicitly: "CTX patches only; no full-resolution HiRISE".
- **Evidence:** `literature_sources.md` L7 (HiRISE); REPORT §1 L20, §3 L47, §8 L196.
- **Suggested replacement:** L24: "Its sharpest camera, HiRISE, can collect up to 28 gigabits in a few seconds." L41: "… cut from 163 larger pictures taken by CTX, a wider camera on the same orbiter. I worked on CTX images, not the sharpest camera's."

### S2 — Seq 1, L26 and L28: the queue is the project's scenario, not how the orbiter works today

- **Sentences:** "So most of what it could capture has to wait, or never comes home at all." "By the time anyone sees a picture, the next ones are already taken."
- **Problem:** Both are stated as present-day operations. The evidence supports only the rate mismatch (28 Gb in seconds against 100 Tb in four years). It does not support the claim that captured images queue up or are thrown away. Nothing in the repository describes how MRO targets are chosen. Mission planners would object if the video implied that images are now taken and then dropped unseen. "Most" is also an inference, not a measured share.
- **Evidence:** `literature_sources.md` L7–8 (only the two rates); REPORT §1 L20 (the report says only that a model "would let the most useful ones reach Earth first").
- **Suggested replacement:** "So it can only send home a small part of what it could photograph. Today, people on Earth pick the targets in advance. But nobody on Earth can react to a picture right after it's taken."

### S3 — Seq 1, L30: "I tried to break it with radiation"

- **Sentence:** "I trained it, I tested it, and I tried to break it with radiation."
- **Problem:** No radiation was used. The bit-flips were simulated in software (Seq 6 L108 says so, eight minutes later). Heard alone, "with radiation" suggests a beam test or a test in orbit.
- **Evidence:** REPORT §6.1 L93–103, §8 L192.
- **Suggested replacement:** "I trained it, I tested it, and I tried to break it with simulated radiation."

### S4 — Seq 2, L43: "Small enough for a spacecraft computer"

- **Sentence:** "Stored with 8 bits each, that's about 1.5 megabytes. Small enough for a spacecraft computer."
- **Problem:** The 5 MB budget is the project's own hypothesis (H). The only context is CubeSat RAM, and the framing file says "Mars-orbiter value still to source". The 1.5 MB is also an estimate (1 byte per parameter, about 1.6 MB with FP32 biases, activations not counted), not a measured file. No spacecraft computer was checked.
- **Evidence:** `00_CADRAGE.md` L46, L63; REPORT R4 L33.
- **Suggested replacement:** "Stored with 8 bits each, that's about 1.5 megabytes, well under the 5-megabyte budget I set myself."

### S5 — Seq 2, L44: "landslides" for mass wasting

- **Sentence:** "I picked three kinds of terrain on slopes: gullies, slope streaks, and landslides."
- **Problem:** The class is "mass wasting" (`fss`), described in the visual check as "rugged slope debris". Landslides are one kind of mass wasting, not the class itself. A planetary geologist would correct the label.
- **Evidence:** `class_codes_check.md` L13, L17, L19; REPORT §5 L79.
- **Suggested replacement:** "… gullies, slope streaks, and what geologists call mass wasting: rock and debris sliding downhill."

### S6 — Seq 3, L57: "a photo of the answer sheet"

- **Sentence:** "It's like studying for an exam with a photo of the answer sheet, just cropped a little differently."
- **Problem:** This overstates the leak. All test images shared a *source picture* with training, but only 195 of 1,614 overlapped a training image on the ground at all. The median overlap was 5 %, and only 7 overlapped by half or more. Most test images were different ground from the same picture: same lighting, same season, same camera settings. That is a real leak, but it is not the answer sheet.
- **Evidence:** `leakage_original_split.json` L19–22.
- **Suggested replacement:** "It's like an exam whose questions come from the same pages you studied. Not the same questions, but the same pages."

### S7 — Seq 3, L59 and L64: the "harder test" caveat applies to both drops, not only the second

- **Sentences:** L59 "The same model drops from 93.8 to 84.3 %. Almost ten points, gone." L64 "Part of that drop may be because the new test set is simply harder."
- **Problem:** The report gives the same caveat for both drops: each re-split changes the test set (1,614 → 1,621 → 1,603 patches, a different class mix) and the training set. Putting the caveat only after the second drop tells the viewer that the first 9.5 points are entirely the leak. That was inferred, not tested.
- **Evidence:** REPORT §4 L71 ("We attribute most of each drop to the leak *(inferred, not tested)*, but each comparison also changes the test set").
- **Suggested replacement (L64):** "In both cases, part of the drop may be because the new test set is simply harder. I can't fully separate the two. But one thing is clear: the first number was too good to trust."

### S8 — Seq 4, L73 / Seq 6, L109 / Seq 7, L118 (also L65): "the honest test"

- **Sentences:** "With the honest test …", "the honest test set is small …", "On an honest test, it gets nine slope images out of ten through …"
- **Problem:** W-02 bans calling the site-split numbers "held-out" or "unseen". 129 of the 1,603 test images, including 43 of the 245 slope images, were in the old test set that chose the model, the slope classes, the recipe and the scrub scenarios. "Honest" claims more than "unseen" does. It also hides limit four: "same place" is a guess from the file names, so some leak may remain.
- **Evidence:** `00_CADRAGE.md` W-02 L70; `site_test_reuse.json` L5–13; REPORT §8 L188, L190.
- **Suggested replacement:** Use "the stricter test" or "the location-checked test" throughout, for example: "On the stricter test, it gets about nine slope images out of ten through, using a fifth of the antenna."

### S9 — Seq 4, L80: "on the ground, in a clean computer, it works"

- **Sentence:** "So, on the ground, in a clean computer, it works."
- **Problem:** What was measured is recall at a 20 % budget on curated, labelled 200 × 200 crops with 15.3 % slope images. Precision was not measured, and neither was a raw image stream with mixed or unlabelled terrain. "It works" goes beyond that, and Seq 6 does not list these limits (see S13).
- **Evidence:** REPORT §5 L85, §8 L195.
- **Suggested replacement:** "So, on clean, hand-cut test images, the sorting passes the bar I set. On a real stream of raw pictures, I haven't tested it."

### S10 — Seq 5, L90: the FP32 numbers come from the old split and an earlier model

- **Sentence:** "In my tests, about five random flips already cost a few points. About fifty flips, and accuracy collapsed to 41 %."
- **Problem:** These come from nb02 on the source-image split, where clean accuracy was 82.8 %. The sweep was not repeated on the site split. The viewer has just heard 75.9 % as the honest accuracy, so "collapsed to 41 %" sounds like 75.9 → 41. The "five" and "fifty" flips are expected values *(computed)*, not counted flips.
- **Evidence:** `kaggle_nb02_v1_results.md` L11 (82.83 → 78.12 → 41.19); `fault_model_counts.md` L13–14; REPORT §6.2 L117 ("This sweep was run before the site split and was not repeated on it").
- **Suggested replacement:** "In an earlier test, on the first split, where the model scored 83 %, about five random flips already cost a few points. About fifty flips, and it fell to 41 %."

### S11 — Seq 5, L90: the 41-flip demo run is one unlucky draw, shown next to a contradicting average

- **Sentence:** "In the demo, one run with 41 flips broke 297 images out of 300."
- **Problem:** Right after "about fifty flips → 41 %", this says 41 flips broke 99 % of images. The two do not fit: on average, about 49 flips still left 41 % right. This is one seeded trial on a 300-image sample, with no campaign behind it on this split. REVIEW_v0.3 S8 asked for exactly this caveat on the demo page. The viewer also has not been told what "the demo" is.
- **Evidence:** `demo_site.json` scenario `fp32_storm_1h` (flips 41, nan_images 297, acc 0.0); nb10 L57; REPORT §7 L184; nb02 L11.
- **Suggested replacement:** "Averages hide bad luck. In one single run of my demo, 41 flips were enough to break 297 images out of 300."

### S12 — Seq 5, L96 and L97: "fails" at 12 h, and "It didn't help"

- **Sentences:** L96 "And if you scrub only every 12 or 24 hours on that day, my requirement fails. The model loses up to about two and a half points on average." L97 "It didn't help: the same extra training without flips did just as well."
- **Problem (L96):** At 12 h the verdict is "not shown to pass", not "shown to fail". In the rerun, three of the four 12 h means are below 1 point (0.64–0.86). In 09b no 12 h lower bound is above 1. The fail rests on the upper end of the interval, as the rule says. A statistician would point out that 12 h is inconclusive. 24 h is clearly over: 3 of 4 lower bounds are above 1 in 09b, and 2 of 4 in the rerun.
- **Problem (L97):** One configuration, three seeds, evaluated at one flip rate, on the source-image split. The report says "no detectable effect", and effects of about ±1.6 points cannot be excluded. "It didn't help" is stronger than that.
- **Evidence:** nb09b L24, L36; nb10 L26, L32, L38, L44, L47; REPORT §6.5 L174, L178; nb05 L17, L20; REPORT §6.3 L132.
- **Suggested replacement (L96):** "If you scrub only every 12 hours on that day, I can't show the loss stays under one point. At 24 hours, it clearly doesn't: up to about two and a half points on average."
- **Suggested replacement (L97):** "In the one setup I tried, it made no difference I could detect: the same extra training without flips did just as well."

### S13 — Seq 6, L106–L112: the limits list leaves out limits the report puts first

- **Sentence:** "Before you take any of this to an orbiter, here's what it doesn't prove." (followed by five items)
- **Problem:** The list is presented as complete, but it leaves out four limits from REPORT §8:
  - (a) Test-set reuse: the phase D gate is "not met", waiver W-02. This is the first item in §8.
  - (b) The big model was not re-tested on the site split.
  - (c) Curated crops only: no raw stream, no precision, CTX only.
  - (d) Only the stored weights were hit. No activations, control logic or multi-bit upsets, and INT8 was simulated in FP32.

  An ML evaluator would ask about (a) first, and a radiation engineer about (d).
- **Evidence:** REPORT §8 L188–196, §6.1 L99–103; `00_CADRAGE.md` W-02 L70.
- **Suggested replacement (add before "None of this makes the result wrong"):** "Six: about one test image in twelve was also in the old test set I used to make my choices. Seven: the images are clean, hand-cut squares, not a raw camera stream. And in my simulation, only the stored weights were hit, not the processor itself."

### S14 — Seq 5, L92: "watching the Sun since the 1990s"

- **Sentence:** "… SOHO, a space telescope watching the Sun since the 1990s, which logged how often its memory flipped."
- **Problem:** "Since the 1990s" says that SOHO is still observing today. The most recent source found says the mission was extended "to the end of 2025" (The Register, 3 Dec 2024). I could not confirm whether it is still operating in Nov 2026. The launch date (2 Dec 1995) and the "1990s" dating of the recorder are not in `literature_sources.md`. REVIEW_v0.3 N2 flagged this and it is still open. The flip counts used are from 2000 and the later solar minimum, not the 1990s.
- **Evidence:** `literature_sources.md` L9–11; REVIEW_v0.3 N2.
- **Suggested replacement:** "… SOHO, a spacecraft launched in 1995 to watch the Sun, which logged how often its memory flipped for years." Add the launch date, with a source, to `literature_sources.md`.

## Nits (10)

| # | Seq, line | Sentence | Problem | Evidence | Suggested replacement |
| --- | --- | --- | --- | --- | --- |
| N1 | 1, L24 | "… up to 28 gigabits in about six seconds." | The source says "in as little as 6 s", which is a lower bound, not a typical time. | `literature_sources.md` L7 | "… up to 28 gigabits in just a few seconds." |
| N2 | 1, L31 | "Some of it worked. One part failed." | More than one part failed: R5 as written (12 h / 24 h), flip-training (no effect), and the phase D gate (W-02). | REPORT R5 L34; §6.3; `00_CADRAGE.md` L78 | "Some of it worked. Some of it didn't." |
| N3 | 2, L41 | "Researchers at TU Dortmund, in Germany …" | Correct (Crossref: Image Analysis Group, TU Dortmund University), but not recorded in `literature_sources.md`, although the script header (L4) says every fact traces there. | Crossref doi:10.3390/rs12233981 | Keep. Add the affiliation row to `literature_sources.md`. |
| N4 | 3, L54 | "A large model, DenseNet-161, gets 93.8 % on the official test." | 93.8 is the project's own retraining (mean of 3 seeds), not an official figure. As written, the viewer can't tell which number is whose until the next sentence. | nb01 L33 | "When I retrained a large model, DenseNet-161, it got 93.8 % on the official test. The paper reports 93.6 %." |
| N5 | 3, L56 | "Some even covered the same patch of ground." | 195 of 1,614 (12 %) partly overlapped a training image, with a median overlap of 5 %. "Covered the same patch" reads as full overlap. | `leakage_original_split.json` L20–22 | "About one in eight even partly overlapped a training image on the ground." |
| N6 | 4, L76 | "Either way, nine out of ten." | Two of the three rerun seeds are below 90 (88.98, 89.39). | nb10 L14 | "Either way, about nine out of ten." |
| N7 | 4, L78 | "… the model recognises slope streaks only 27 % of the time." | From the rerun only (nb10), 49 images from 4 places. With so few places, this number can move a lot. | nb10 L51, L53 | "… only 27 % of the time, and that's from just 49 images in 4 places." |
| N8 | 5, L94 | "The fix that matters is scrubbing …" | Both parts matter. In the demo, unprotected FP32 with hourly scrubbing still broke (S11), so scrubbing alone is not the fix. | `demo_site.json` `fp32_storm_1h` | "The second part of the fix is scrubbing …" |
| N9 | 5, L93–L95 | "Its worst day was the 14th of July 2000 …" applied to Mars | A solar storm seen at L1 does not hit Mars the same way. The cosmic-ray argument for using SOHO "says nothing about solar particle events". Seq 6 item one covers this only in general terms. | REPORT §6.4 L142 | Add to Seq 6, item one: "And a solar storm that hits near Earth doesn't hit Mars the same way." |
| N10 | 7, L121; header L4 | "The code, the report and every number are linked below." | The report is "Not yet re-reviewed" (v0.4, L3), and R7 is "pass (pending re-review)". Two facts in the script are not yet in `literature_sources.md` (N3, S14). The repository and demo are private for now. | REPORT L3, L36, L182 | Keep, but only once the links are public and R7 is closed. |

## Counts

Blocking 3, should fix 14, nits 10.
