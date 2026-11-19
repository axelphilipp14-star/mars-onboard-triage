# Lessons

Each lesson links to the anomaly report or evidence that taught it. Lessons carried over from the predecessor experiment (project 9, EuroSAT):

- Number format matters more than size: BF16 is as fragile as FP32 per unit of radiation; INT8 barely moves. (project 9 phase 2, 3 seeds × 20 trials)
- NaNs under FP16 come from the computation, not from storage.
- Clipping weights to the clean per-layer maximum restores ~97.8 % accuracy for all floating formats.
