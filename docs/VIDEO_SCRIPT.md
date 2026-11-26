# Video script — Mars on-board triage

Target: 10–12 min, ~1,500 words at ~140 words/min. Narration: ElevenLabs voice "Eric". Style: chalk on deep black. English.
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
| One camera on NASA's Mars Reconnaissance Orbiter can collect up to 28 gigabits in about six seconds. | "28 Gb · ~6 s" written next to the camera. |
| In its first four years at Mars, the whole spacecraft sent back about 100 terabits. | "100 Tb · 4 years" under the antenna. A thick pipe in, a thin straw out. |
| So most of what it could capture has to wait, or never comes home at all. | Images pile up in a queue; the ones at the back fade. |
| Why not let scientists on Earth choose? Because Mars is far. A radio message takes between 3 and 22 minutes to get there, one way. | A signal crawls from Earth to Mars; a clock shows "3–22 min". |
| By the time anyone sees a picture, the next ones are already taken. | The orbiter keeps snapping while the signal is still travelling. |
| So here's the idea. Put a tiny AI on board. Let it look at each image and decide which ones go home first. | A small chip appears inside the orbiter; images reorder themselves in the queue. |
| I built that, with AI coding agents. I trained it, I tested it, and I tried to break it with radiation. | Three chalk words: TRAIN · TEST · BREAK. |
| Some of it worked. One part failed. And along the way, I found that the official test for this dataset gives a score that's too good. | "93.8 %" written, then a chalk question mark next to it. |
| Let's start with the mission. | Cut to sequence 2. |

Sources: McEwen et al. 2007 (28 Gb, 6 s); NASA JPL 2010 (100 Tb, 4 years); NASA Mars Relay Network (3–22 min). All in `docs/evidence/literature_sources.md`.

## Sequence 2 — Teaching a tiny model Mars (1:30–3:00, ~210 words)

| Narration | On screen |
| --- | --- |
| To sort pictures of Mars, the AI first has to know what it's looking at. | The orbiter's chip zooms in; a blank chalk square. |
| Researchers at TU Dortmund, in Germany, built a dataset for exactly that. It's called DoMars16k: 16,150 small black-and-white images of the Martian surface, cut from 163 larger pictures taken by an orbiter camera called CTX. | Big CTX strips drawn, then cut into a grid of small squares. "16,150 · 163 · CTX" |
| Each small image is labelled with one of 15 kinds of terrain: craters, dunes, cliffs, smooth plains, and so on. | 15 tiles appear in a grid, each with a chalk label. |
| I used a model called MobileNetV3-Small. It has about 1.5 million numbers inside it, its weights. Stored with 8 bits each, that's about 1.5 megabytes. Small enough for a spacecraft computer. | A little network drawn as stacked layers; "1.5 MB" next to a floppy-sized box. |
| Now, which images go home first? I picked three kinds of terrain on slopes: gullies, slope streaks, and landslides. | Three tiles light up in the grid. |
| Why those? Because cameras watching Mars over the years have seen gullies change today. Something is still moving on those slopes. Those are the pictures scientists don't want to wait for. | Before/after sketch of a gully, a new chalk line appearing. |
| The rule is simple. For each image, the model gives a score: how likely it is to be one of those three. The orbiter sends the highest scores first. | Images slide into a queue, sorted by a number above each one. |
| Simple idea. But before trusting it, I had to check one thing: how good is the model, really? | "How good, really?" written in chalk. |

## Sequence 3 — The number that was too good (3:00–5:00, ~280 words)

| Narration | On screen |
| --- | --- |
| Every dataset like this comes with a split. Most images are used to train the model. A separate set is kept aside to test it, like an exam the model has never seen. | The 16,150 tiles split into two piles: TRAIN (big) and TEST (small). |
| First, I checked the official score. A large model, DenseNet-161, gets 93.8 % on the official test. The paper reports 93.6 %. So far, so good. | "93.8 %" next to "paper: 93.6 %", a chalk tick. |
| Then I looked at where the test images come from. Remember, every small image is cut from a big picture. | A test tile traces back to its big CTX strip. |
| Every single test image, all 1,614 of them, came from a big picture that also gave images to the training set. Some even covered the same patch of ground. | Lines from the test pile run into training tiles of the same strip; overlapping squares flash. |
| It's like studying for an exam with a photo of the answer sheet, just cropped a little differently. | An exam page next to a cropped copy of it. |
| So I split the data again, this time by big picture: all the images from one picture go to training, or all go to test. Never both. | Strips are coloured as whole units and moved to one side or the other. |
| The same model drops from 93.8 to 84.3 %. Almost ten points, gone. | "93.8 → 84.3" with the gap shaded. |
| I thought that was the end of it. It wasn't. | Beat. Black screen. |
| I asked an independent reviewer, another AI agent that hadn't seen the work, to check everything. It found a second leak. | A second chalk figure with a magnifying glass. |
| Orbiters photograph the same places on Mars more than once. So two different big pictures could show the same hillside, one in training, one in test. | Two strips overlap on a sketch of the same crater. |
| I grouped the images by location and split again. My small model went from 82.8 to 75.9 %. | "82.8 → 75.9". |
| Part of that drop may be because the new test set is simply harder. I can't fully separate the two. But one thing is clear: the first number was too good to trust. | "too good to trust" underlined. |
| So, with an honest test, does the sorting still work? | Cut to sequence 4. |

Sources: Wilhelm et al. 2020 (DoMars16k, 93.62); `kaggle_nb01_v1_results.md` (93.80, 84.29); `leakage_original_split.json` (1,614, 195 overlaps); `kaggle_nb09b_v1_results.md` (82.81 → 75.88); Dundas et al. 2015 (gully activity).
