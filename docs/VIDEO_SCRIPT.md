# Video script — Mars on-board triage

Target: 10–12 min, ~1,700 words (v2, after fact-check) at ~140 words/min. Narration: ElevenLabs voice "Eric". Style: chalk on deep black. English.
Order (decided 23/11): the mission first, the leak as the twist around the first third, radiation last. Every number below traces to `docs/REPORT.md` v0.4 or `docs/evidence/`.

## Plan

| # | Sequence | Time | Words | What the viewer takes away |
| --- | --- | --- | --- | --- |
| 1 | The antenna problem | 0:00–1:30 | ~210 | An orbiter sees more than it can send, and Earth is too far to choose live. |
| 2 | Teaching a tiny model Mars | 1:30–3:00 | ~210 | 15 landforms, 16,150 images, a 1.5 MB model; why slopes go first. |
| 3 | The number that was too good | 3:00–5:00 | ~280 | 93.8 % → the test set shared images with training → 84.3 %. Then a second leak → 75.9 %. |
| 4 | Does the sorting work? | 5:00–6:45 | ~240 | 92.8 % of slopes in the first 20 % sent, vs 20 % at random. Slope streaks only 27 %. |
| 5 | Space flips bits | 6:45–9:00 | ~310 | 41 flipped bits break FP32; INT8 / clipping hold; scrub hourly in a storm; fails at 12 h / 24 h. Flip-training: no gain. |
| 6 | What this does and doesn't prove | 9:00–10:30 | ~210 | Rates from SOHO, not Mars; small test set; a condition, not a guarantee. |
| 7 | Close | 10:30–11:15 | ~100 | The useful result is a rule an engineer can use; code and report linked. |

## Sequence 1 — The antenna problem (0:00–1:30, ~210 words)

| Narration | On screen |
| --- | --- |
| Right now, a spacecraft is circling Mars, taking pictures. | Black. A chalk circle draws Mars; a small orbiter traces an orbit. |
| And it has a problem. It sees far more than it can ever send home. | The orbiter fills up with small square images; a thin antenna beam reaches a tiny Earth at the edge. |
| Its sharpest camera, HiRISE, on NASA's Mars Reconnaissance Orbiter, can collect up to 28 gigabits in just a few seconds. | "28 Gb · ~6 s" written next to the camera. |
| In its first four years at Mars, the whole spacecraft sent back about 100 terabits. | "100 Tb · 4 years" under the antenna. A thick pipe in, a thin straw out. |
| So it can only send home a small part of what it could photograph. | Images pile up in a queue; the ones at the back fade. |
| Today, people on Earth pick the targets in advance. But Mars is far. A radio message takes between 3 and 22 minutes to get there, one way. | A signal crawls from Earth to Mars; a clock shows "3–22 min". |
| Nobody on Earth can react to a picture right after it's taken. | The orbiter keeps snapping while the signal is still travelling. |
| So here's the idea. Put a tiny AI on board. Let it look at each image and decide which ones go home first. | A small chip appears inside the orbiter; images reorder themselves in the queue. |
| I built that, with AI coding agents. I trained it, I tested it, and I tried to break it with simulated radiation. | Three chalk words: TRAIN · TEST · BREAK. |
| Some of it worked. Some of it didn't. And along the way, I found that the official test for this dataset gives a score that's too good. | "93.8 %" written, then a chalk question mark next to it. |
| Let's start with the mission. | Cut to sequence 2. |

Sources: McEwen et al. 2007 (HiRISE: 28 Gb in as little as 6 s); NASA JPL 2010 (100 Tb, 4 years); NASA Mars Relay Network (3–22 min). All in `docs/evidence/literature_sources.md`.

## Sequence 2 — Teaching a tiny model Mars (1:30–3:00, ~210 words)

| Narration | On screen |
| --- | --- |
| To sort pictures of Mars, the AI first has to know what it's looking at. | The orbiter's chip zooms in; a blank chalk square. |
| Researchers at TU Dortmund, in Germany, built a dataset for exactly that. It's called DoMars16k: 16,150 small black-and-white images of the Martian surface, cut from 163 larger pictures taken by CTX, a wider camera on the same orbiter. I worked on CTX images, not HiRISE ones. | Big CTX strips drawn, then cut into a grid of small squares. "16,150 · 163 · CTX" |
| Each small image is labelled with one of 15 kinds of terrain: craters, dunes, cliffs, smooth plains, and so on. | 15 tiles appear in a grid, each with a chalk label. |
| I used a model called MobileNetV3-Small. It has about 1.5 million numbers inside it, its weights. Stored with 8 bits each, that's about 1.5 megabytes, well under the 5-megabyte budget I set myself. | A little network drawn as stacked layers; "1.5 MB" next to a floppy-sized box. |
| Now, which images go home first? I picked three kinds of terrain on slopes: gullies, slope streaks, and what geologists call mass wasting: rock and debris sliding downhill. | Three tiles light up in the grid. |
| Why those? Because cameras watching Mars over the years have seen gullies change today. Something is still moving on those slopes. Those are the pictures scientists don't want to wait for. | Before/after sketch of a gully, a new chalk line appearing. |
| The rule is simple. For each image, the model gives a score: how likely it is to be one of those three. The orbiter sends the highest scores first. | Images slide into a queue, sorted by a number above each one. |
| Simple idea. But before trusting it, I had to check one thing: how good is the model, really? | "How good, really?" written in chalk. |

## Sequence 3 — The number that was too good (3:00–5:00, ~280 words)

| Narration | On screen |
| --- | --- |
| Every dataset like this comes with a split. Most images are used to train the model. A separate set is kept aside to test it, like an exam the model has never seen. | The 16,150 tiles split into two piles: TRAIN (big) and TEST (small). |
| First, I checked the official score. When I retrained a large model, DenseNet-161, it got 93.8 % on the official test. The paper reports 93.6 %. So far, so good. | "93.8 %" next to "paper: 93.6 %", a chalk tick. |
| Then I looked at where the test images come from. Remember, every small image is cut from a big picture. | A test tile traces back to its big CTX strip. |
| Every single test image, all 1,614 of them, came from a big picture that also gave images to the training set. About one in eight even partly overlapped a training image on the ground. | Lines from the test pile run into training tiles of the same strip; overlapping squares flash. |
| It's like an exam whose questions come from the same pages you studied. Not the same questions, but the same pages. | An exam page next to a cropped copy of it. |
| So I split the data again, this time by big picture: all the images from one picture go to training, or all go to test. Never both. | Strips are coloured as whole units and moved to one side or the other. |
| The same model drops from 93.8 to 84.3 %. Almost ten points, gone. | "93.8 → 84.3" with the gap shaded. |
| I thought that was the end of it. It wasn't. | Beat. Black screen. |
| I asked an independent reviewer, another AI agent that hadn't seen the work, to check everything. It found a second leak. | A second chalk figure with a magnifying glass. |
| Orbiters photograph the same places on Mars more than once. So two different big pictures could show the same hillside, one in training, one in test. | Two strips overlap on a sketch of the same crater. |
| I grouped the images by location and split again. This time I could only re-test my small model, not the big one. It went from 82.8 to 75.9 %. | "82.8 → 75.9". |
| In both cases, part of the drop may be because the new test set is simply harder. I can't fully separate the two. But one thing is clear: the first number was too good to trust. | "too good to trust" underlined. |
| So, on a stricter test, does the sorting still work? | Cut to sequence 4. |

Sources: Wilhelm et al. 2020 (DoMars16k, 93.62); `kaggle_nb01_v1_results.md` (93.80, 84.29); `leakage_original_split.json` (1,614, 195 overlaps); `kaggle_nb09b_v1_results.md` (82.81 → 75.88); Dundas et al. 2015 (gully activity).

## Sequence 4 — Does the sorting work? (5:00–6:45, ~240 words)

| Narration | On screen |
| --- | --- |
| On the stricter test, the model gets about three images out of four right. That's not great for naming terrain. But naming isn't the job. Sorting is. | "75.9 %" small; the word SORT written large. |
| In the test set, about 15 % of the images are slopes, the ones we want first. Now imagine the antenna only has room for one image in five. | 1,603 tiles; 245 glow. A gate opens for the first 20 %. |
| Send them in random order, and you get about 20 % of the slope images. One in five. Most of the good stuff waits. | Random queue: few glowing tiles pass the gate. "20 %" |
| Send them in the model's order, and 92.8 % of the slope images make it through. When I ran everything again from scratch, I got 90.5 %. Either way, about nine out of ten. | Sorted queue: almost all glowing tiles pass. "92.8 % · rerun 90.5 %" |
| Flip it around: to get 90 % of the slopes home, you need to send only 17 to 19 % of the images, instead of 90 % of everything. | A slider stops at ~18 %. |
| But there's a weak spot. Of my three slope types, the model recognises slope streaks only 27 % of the time, and that's from just 49 images in 4 places. | Slope-streak tile with "27 %" in chalk. |
| Overall, the sorting still gets about nine slope images in ten through. But I didn't check how many of the streaks themselves make it. My guess is that when the model gets a streak wrong, it calls it another kind of slope, so its score stays high. That's a guess, not a measurement. | Streak tile labelled "gully?", still near the front of the queue; "(guess)" written small. |
| So, on clean, hand-cut test images, the sorting passes the bar I set. On a real stream of raw pictures, I haven't tested it. | A tick next to SORT. |
| But a computer around Mars is not clean. | The chip in the orbiter; first specks of light hit it. |

## Sequence 5 — Space flips bits (6:45–9:00, ~310 words)

| Narration | On screen |
| --- | --- |
| Out there, particles from the Sun and from deep space hit the spacecraft all the time. When one hits a memory chip, it can flip a bit: a 0 becomes a 1. | A particle streaks in; one digit in a row of 0s and 1s flips. |
| The model is just numbers stored in memory. Flip the wrong bit, and one of those numbers changes. | A weight "0.031" turns into an enormous number. |
| Normally the weights are stored in a format called 32-bit floating point. Some of its bits control the size of the number. Flip one of those, and a tiny weight can become astronomically large. | The 32 bits drawn; the exponent bits highlighted; "× 2¹²⁸". |
| In an earlier test, on the first split, where the model scored 83 %, about five random flips already cost a few points. About fifty flips, and it fell to 41 %. And averages hide bad luck: in one single run of my demo, 41 flips were enough to break 297 images out of 300. | Accuracy line falling. Grid of tiles turning red. |
| There are two fixes. Store each weight as an 8-bit integer instead: the worst possible flip moves a weight by a limited amount. Or keep the 32-bit format but clip every weight back into its normal range. | An 8-bit box with a ruler showing a bounded jump; a clamp on a weight. |
| How many flips should we expect? I couldn't find a per-bit flip rate measured around Mars that I could use directly. So I used the closest record I could find: SOHO, a spacecraft launched in 1995 to watch the Sun, which logged for years how often its memory flipped. | SOHO sketch; a counter ticking. |
| Its worst day was the 14th of July 2000, a huge solar storm: up to 80 flips a minute at the peak. | "14 Jul 2000 · 80 / min" with a flare. |
| The second part of the fix is scrubbing: regularly rewriting the weights from a protected copy, erasing the flips. | A wiper sweeps the memory clean. |
| In quiet conditions, scrubbing once a day is enough. On that storm day, scrubbing every hour keeps the loss under one point. At the very peak of the storm, the 8-bit model passed in one run and failed in the other. It's on the edge. | Three clocks: 1 day ✔, 1 hour ✔, peak hour "?". |
| If you scrub only every 12 hours on that day, I can't show the loss stays under one point. At 24 hours, it clearly doesn't: up to about two and a half points on average. | 12 h and 24 h clocks with crosses. |
| I also tried training the model with flips injected, hoping it would learn to resist. In the one setup I tried, it made no difference I could detect: the same extra training without flips did just as well. | "flip training: no gain". |
| So the result isn't "it survives radiation". It's a rule: scrub often enough for the solar weather. | The rule written in a box. |

Sources: `kaggle_nb09b_v1_results.md`, `kaggle_nb10_v1_results.md` (recall, per-class, phase D); `kaggle_nb02_v1_results.md` (FP32 4.7 pts at ~5 flips, 41 % at ~50); `demo_site.json` (41 flips, 297/300); Curdt & Fleck 2015, arXiv:1505.07952 (SOHO counts, 80/min); `kaggle_nb05_v1_results.md` (flip training).

## Sequence 6 — What this does and doesn't prove (9:00–10:30, ~210 words)

| Narration | On screen |
| --- | --- |
| Before you take any of this to an orbiter, here's what it doesn't prove. | A chalk list titled "LIMITS" starts writing. |
| One: the radiation rates come from SOHO, a spacecraft near Earth, not from one around Mars. Its memory is old, and a newer chip could be more or less sensitive. And a solar storm that hits near Earth doesn't hit Mars the same way. For the 8-bit model, there's almost no margin: a chip just a little more sensitive than SOHO's could already break my requirement. | "1. Rates: SOHO, not Mars" · "margin ≈ 0". |
| Two: the flips are simulated. I never ran the model on real space hardware, and I assumed the memory has no built-in error correction. | "2. Simulated, no real chip". |
| Three: the stricter test set is small: 23 big pictures from 17 places. Numbers from so few places can move a lot. | "3. 23 images · 17 places". |
| Four: "same place" was a guess from the coordinates in the file names. I didn't check the real outlines of each picture. | "4. Same place = guessed". |
| And five: I tested scrubbing every hour, every 12 hours and every day. What happens in between, I don't know. Six: about one test image in twelve was also in the old test set I used to make my choices. And seven: the images are clean, hand-cut squares, not a raw camera stream, and in my simulation only the stored weights were hit, not the processor itself. | "5. 2–11 h: not tested" · "6. Test reuse" · "7. Clean crops, weights only". |
| None of this makes the result wrong. It sets where it stops. | The list gets a frame. |

## Sequence 7 — Close (10:30–11:15, ~100 words)

| Narration | On screen |
| --- | --- |
| So, can a tiny AI choose what a Mars orbiter sends home first? On the stricter test, it gets about nine slope images out of ten through, using a fifth of the antenna. | The sorted queue again; most glowing tiles through the gate. |
| Can it survive radiation? Only with a rule: weights stored in a protected format, and memory scrubbed as often as the solar weather demands. And for the 8-bit version, with almost no margin. | The rule box from sequence 5. |
| And the most useful thing I found might be the check itself: a test that looks honest can still leak, twice. | "Big model: 93.8 → 84.3 · Small model: 82.8 → 75.9". |
| The code, the report and every number are linked below. If you work on AI on board spacecraft, I'd love to know what I got wrong. | Repository and report links in chalk; fade to black. |

Sources: `docs/REPORT.md` v0.4 §§ 3, 6.5, 8 (limits); `00_CADRAGE.md` W-01 (INT8 margin 1.06×); `site_test_reuse.json` (23 CTX images, 17 site groups).

Fact-check: `docs/REVIEW_SCRIPT_v1.md` (3 blocking, 14 should fix, 10 nits) — all blocking and should-fix items applied in v2, plus nits N1–N9. N10 open until the repository is public.
