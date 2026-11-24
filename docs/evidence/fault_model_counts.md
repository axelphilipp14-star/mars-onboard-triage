# Fault-model counts (computed locally, 2026-11-24)

Computed with torchvision (CPU, `mobilenet_v3_small(weights=None)`, classifier head replaced by 15 outputs, as in `src/train.py`).

- Weights attacked (Conv2d + Linear `.weight`, as in `src/faults.py`): **1,517,192**
- All MobileNetV3-Small parameters (15 classes): **1,533,231** (INT8 size estimate in `train.py`: 1 byte per parameter = 1.53 MB)
- DenseNet-161 parameters (15 classes): **26,505,135** → ratio 17.3

Expected number of flips per trial = attacked weights × bits per weight × BER (these are expected values, not measured counts):

| BER | FP32 (32 bits) | INT8 (8 bits) |
|---|---|---|
| 1e-7 | 4.9 | 1.2 |
| 1e-6 | 48.6 | 12.1 |
| 1e-5 | 485.5 | 121.4 |
| 1e-4 | 4,855 | 1,214 |
