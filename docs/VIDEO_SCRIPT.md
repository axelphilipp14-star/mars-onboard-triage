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
| I built that. I trained it, I tested it, and I tried to break it with radiation. | Three chalk words: TRAIN · TEST · BREAK. |
| Some of it worked. One part failed. And along the way, I found that the official test for this dataset gives a score that's too good. | "93.8 %" written, then a chalk question mark next to it. |
| Let's start with the mission. | Cut to sequence 2. |

Sources: McEwen et al. 2007 (28 Gb, 6 s); NASA JPL 2010 (100 Tb, 4 years); NASA Mars Relay Network (3–22 min). All in `docs/evidence/literature_sources.md`.
