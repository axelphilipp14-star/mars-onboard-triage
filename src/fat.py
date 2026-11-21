"""Fault-aware fine-tuning (phase C): continue training a clean checkpoint while
random bit-flips are injected into its INT8 weights at every batch.

One change versus the baseline: the forward pass sees INT8 weights with flips at --ber.
The gradient computed on the faulty weights is applied to the clean fp32 weights
(straight-through estimator). Everything else follows the authors' protocol
(SGD momentum 0.9, batch 64, no augmentation). No checkpoint selection:
the LAST epoch is kept, so the validation set is not used to pick a lucky epoch.

Usage:
  python fat.py --data DIR --split-csv CSV --init best.pt --model mobilenet_v3_small \
                --ber 1e-3 --epochs 10 --lr 0.001 --seed 0 --out results/fat_s0
"""
import argparse
import json
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).parent))
from train import build, load_split, to_tensor, prep, predict, set_seed  # noqa: E402
from faults import Injector  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--split-csv", required=True)
    ap.add_argument("--init", required=True)
    ap.add_argument("--model", default="mobilenet_v3_small")
    ap.add_argument("--ber", type=float, default=1e-3)
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--lr", type=float, default=0.001)
    ap.add_argument("--bs", type=int, default=64)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0, help="debug: use only N train images")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    set_seed(a.seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    sp, classes = load_split(a.data, a.split_csv, "split")
    tr = sp["train"][: a.limit] if a.limit else sp["train"]
    va = sp["val"][: a.limit] if a.limit else sp["val"]
    xtr, ytr = to_tensor(tr)
    xva, yva = to_tensor(va)

    model = build(a.model, len(classes)).to(dev)
    model.load_state_dict(torch.load(a.init, map_location=dev))
    opt = torch.optim.SGD(model.parameters(), lr=a.lr, momentum=0.9)
    gen = torch.Generator().manual_seed(2000 + a.seed)
    log = open(out / "train_log.csv", "w")
    log.write("epoch,train_loss,val_acc_clean,seconds\n")
    t0 = time.time()
    for ep in range(a.epochs):
        model.train()
        perm = torch.randperm(len(xtr), generator=gen)
        tot, n = 0.0, 0
        for i in range(0, len(perm), a.bs):
            b = perm[i:i + a.bs]
            xb, yb = prep(xtr[b], dev), ytr[b].to(dev)
            inj = Injector(model)          # snapshot of the current clean weights
            inj.apply("int8", a.ber, gen)  # forward sees faulty INT8 weights
            loss = F.cross_entropy(model(xb), yb)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            inj.restore()                  # back to clean fp32 weights before the update
            opt.step()
            tot += loss.item() * len(b)
            n += len(b)
        v = (predict(model, xva, dev).argmax(1) == yva).float().mean().item()
        log.write(f"{ep},{tot/n:.5f},{v:.5f},{time.time()-t0:.0f}\n")
        log.flush()
        print(f"[fat s{a.seed}] ep {ep} loss {tot/n:.4f} val_clean {v:.4f}", flush=True)
    torch.save(model.state_dict(), out / "last.pt")
    json.dump(dict(model=a.model, seed=a.seed, ber=a.ber, epochs=a.epochs, lr=a.lr,
                   val_acc_clean_last=v, seconds=round(time.time() - t0),
                   torch=torch.__version__), open(out / "metrics.json", "w"), indent=2)


if __name__ == "__main__":
    main()
