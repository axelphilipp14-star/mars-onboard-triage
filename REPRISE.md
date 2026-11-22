# Resume instructions (read first)

1. Read `docs/PROGRESS.md`, `docs/A_TRANCHER.md` and `docs/retours-axel/` (answer each return: right / half right / wrong, then tick the task in `docs/POUR_AXEL.md`). In PROGRESS, the last line = where we are and the next action. Also read every file in `docs/anomalies/`.
2. Read `docs/00_CADRAGE.md` (requirements, gates). Never lower a threshold silently: measure the ceiling or write a waiver.
3. Rules: one change per experiment, then measure. Trace a failure before fixing it. A score that looks too good is a suspect. Every published number names its artifact, committed before the number is written. Commit and push after each step.
4. Owner: Axel (decides, validates). Explain every step simply in French; define each new word.
5. Compute: Kaggle GPU T4 x2 (30 h/week). Notebooks live in `notebooks/`.
