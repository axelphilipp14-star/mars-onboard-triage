"""Train + evaluate one DoMars16k classifier. One run = one (model, split, seed).

Protocol copied from the authors' code (github.com/thowilh/geomars, src/training.py):
  resize 224, grey->RGB, ImageNet normalisation, no augmentation,
  SGD lr 0.01 momentum 0.9, batch 64, 30 epochs, cross-entropy,
  ImageNet-pretrained weights, all layers trained,
  checkpoint = best validation accuracy, then evaluated once on test.

Usage:
  python train.py --data DIR --split-csv CSV --split-col split|orig_split \
                  --model densenet161 --seed 0 --out results/RUN_NAME
Writes: OUT/metrics.json, OUT/test_predictions.csv, OUT/train_log.csv, OUT/best.pt
"""
import argparse
import csv
import json
import os
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision
from PIL import Image

MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def set_seed(s):
    random.seed(s)
    np.random.seed(s)
    torch.manual_seed(s)
    torch.cuda.manual_seed_all(s)


def build(name, n_cls):
    w = "DEFAULT"
    m = getattr(torchvision.models, name)(weights=w)
    if name.startswith("densenet"):
        m.classifier = nn.Linear(m.classifier.in_features, n_cls)
    elif name.startswith("resnet"):
        m.fc = nn.Linear(m.fc.in_features, n_cls)
    elif name.startswith("mobilenet") or name.startswith("efficientnet"):
        last = m.classifier[-1]
        m.classifier[-1] = nn.Linear(last.in_features, n_cls)
    else:
        raise ValueError(name)
    return m


def load_split(data, csv_path, col):
    rows = list(csv.DictReader(open(csv_path)))
    classes = sorted({r["cls"] for r in rows})
    idx = {c: i for i, c in enumerate(classes)}
    # locate each file in the original folder tree (orig_split/cls/file)
    out = {"train": [], "val": [], "test": []}
    for r in rows:
        path = Path(data) / r["orig_split"] / r["cls"] / r["file"]
        out[r[col]].append((str(path), idx[r["cls"]], r["file"]))
    return out, classes


def to_tensor(items):
    x = np.stack([np.array(Image.open(p).convert("L"), dtype=np.uint8) for p, _, _ in items])
    y = np.array([c for _, c, _ in items], dtype=np.int64)
    return torch.from_numpy(x), torch.from_numpy(y)


def prep(xb, dev):
    xb = xb.to(dev, non_blocking=True).float().div_(255).unsqueeze(1)
    xb = F.interpolate(xb, size=(224, 224), mode="bilinear", align_corners=False, antialias=True)
    xb = xb.expand(-1, 3, -1, -1)
    return (xb - MEAN.to(dev)) / STD.to(dev)


@torch.no_grad()
def predict(model, x, dev, bs=256):
    model.eval()
    out = []
    for i in range(0, len(x), bs):
        with torch.autocast("cuda", dtype=torch.float16, enabled=dev == "cuda"):
            out.append(model(prep(x[i:i + bs], dev)).float().softmax(1).cpu())
    return torch.cat(out)


def macro_f1(y, p, n):
    f = []
    for c in range(n):
        tp = ((p == c) & (y == c)).sum().item()
        fp = ((p == c) & (y != c)).sum().item()
        fn = ((p != c) & (y == c)).sum().item()
        f.append(0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn))
    return float(np.mean(f)), f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--split-csv", required=True)
    ap.add_argument("--split-col", default="split")
    ap.add_argument("--model", default="densenet161")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--bs", type=int, default=64)
    ap.add_argument("--lr", type=float, default=0.01)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    set_seed(a.seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    sp, classes = load_split(a.data, a.split_csv, a.split_col)
    xtr, ytr = to_tensor(sp["train"])
    xva, yva = to_tensor(sp["val"])
    xte, yte = to_tensor(sp["test"])

    model = build(a.model, len(classes)).to(dev)
    opt = torch.optim.SGD(model.parameters(), lr=a.lr, momentum=0.9)
    scaler = torch.cuda.amp.GradScaler(enabled=dev == "cuda")
    g = torch.Generator().manual_seed(a.seed)
    best_acc, best_ep, t0 = -1.0, -1, time.time()
    log = open(out / "train_log.csv", "w")
    log.write("epoch,train_loss,val_acc,seconds\n")
    for ep in range(a.epochs):
        model.train()
        perm = torch.randperm(len(xtr), generator=g)
        tot, n = 0.0, 0
        for i in range(0, len(perm), a.bs):
            b = perm[i:i + a.bs]
            xb, yb = prep(xtr[b], dev), ytr[b].to(dev)
            with torch.autocast("cuda", dtype=torch.float16, enabled=dev == "cuda"):
                loss = F.cross_entropy(model(xb), yb)
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            tot += loss.item() * len(b)
            n += len(b)
        va = (predict(model, xva, dev).argmax(1) == yva).float().mean().item()
        log.write(f"{ep},{tot/n:.5f},{va:.5f},{time.time()-t0:.0f}\n")
        log.flush()
        if va > best_acc:
            best_acc, best_ep = va, ep
            torch.save(model.state_dict(), out / "best.pt")
        print(f"[{a.model} {a.split_col} s{a.seed}] ep {ep} loss {tot/n:.4f} val {va:.4f}", flush=True)

    model.load_state_dict(torch.load(out / "best.pt", map_location=dev))
    pr = predict(model, xte, dev)
    p = pr.argmax(1)
    acc = (p == yte).float().mean().item()
    mf1, per = macro_f1(yte, p, len(classes))
    n_test = len(yte)
    ci = 1.96 * (acc * (1 - acc) / n_test) ** 0.5
    nparam = sum(t.numel() for t in model.parameters())
    res = dict(model=a.model, split=a.split_col, seed=a.seed, n_test=n_test,
               test_acc=acc, test_acc_ci95_binomial=ci, test_macro_f1=mf1,
               per_class_f1=dict(zip(classes, per)), best_val_acc=best_acc,
               best_epoch=best_ep, n_params=nparam,
               fp32_MB=nparam * 4 / 1e6, int8_MB=nparam / 1e6,
               train_seconds=round(time.time() - t0),
               torch=torch.__version__, torchvision=torchvision.__version__,
               gpu=torch.cuda.get_device_name(0) if dev == "cuda" else "cpu")
    json.dump(res, open(out / "metrics.json", "w"), indent=2)
    with open(out / "test_predictions.csv", "w") as f:
        f.write("file,true,pred," + ",".join(f"p_{c}" for c in classes) + "\n")
        for (pth, c, fn), pp, row in zip(sp["test"], p.tolist(), pr.tolist()):
            f.write(f"{fn},{classes[c]},{classes[pp]}," + ",".join(f"{v:.4f}" for v in row) + "\n")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
