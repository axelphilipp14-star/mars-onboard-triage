# Lessons

Each lesson links to the anomaly report or evidence that taught it. Lessons carried over from the predecessor experiment (project 9, EuroSAT):

- Number format matters more than size: BF16 is as fragile as FP32 per unit of radiation; INT8 barely moves. (project 9 phase 2, 3 seeds × 20 trials)
- NaNs under FP16 come from the computation, not from storage.
- Clipping weights to the clean per-layer maximum restores ~97.8 % accuracy for all floating formats.

- **Split by the unit of independence.** DoMars16k cuts many patches from each source image and splits per patch: 100 % of test patches share a source image with train. Name the independent unit before splitting, and calibrate the leak check on a known-leaky split. → AN-001
- **A reproduced number can still be the wrong number.** We reproduced the paper exactly (93.80 vs 93.62), and the same model scores 84.29 once source images are kept apart. Reproduction validates the pipeline, not the evaluation protocol. → AN-001, `docs/evidence/kaggle_nb01_v1_results.md`
