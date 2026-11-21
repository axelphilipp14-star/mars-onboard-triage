"""Bit-flip campaign + triage metrics for one trained checkpoint (phase C, R3 and R5).

What one "trial" is:
  1. copy the clean weights of every Conv2d / Linear layer (biases and BatchNorm are not injected),
  2. store them in a number FORMAT (fp32, or int8 = per-tensor symmetric quantisation),
  3. flip each stored bit independently with probability BER (bit error rate over one scrub interval),
  4. optionally CLIP each tensor back to its clean [min, max] range (and NaN -> 0),
  5. run the whole test set once, in fp32, and measure accuracy + triage recall.

Triage rule (R3): score(image) = sum of predicted probabilities of the PRIORITY classes.
Images are downlinked in decreasing score order. recall@b = share of true priority-class
images that are inside the first b % of the queue. A random order gives recall@b = b.

Usage:
  python faults.py --data DIR --split-csv CSV --ckpt best.pt --model mobilenet_v3_small \
      --priority fsg,fss,fsf --trials 100 --seed 0 --out results/faults_X.csv
"""
import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, str(Path(__file__).parent))
from train import build, load_split, to_tensor, prep  # noqa: E402

BERS = [1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3]
FORMATS = ["fp32", "fp32_clip", "int8"]
BUDGETS = [0.05, 0.10, 0.20, 0.30, 0.50]


def target_layers(model):
    return [m for m in model.modules() if isinstance(m, (nn.Conv2d, nn.Linear))]


def triage_recall(probs, y, prio_idx, budgets=BUDGETS):
    """probs: (N, C) tensor; y: (N,) labels. Returns {budget: recall}."""
    score = probs[:, prio_idx].sum(1)
    score = torch.nan_to_num(score, nan=-1.0)
    order = torch.argsort(score, descending=True)
    is_p = torch.isin(y, torch.tensor(prio_idx, device=y.device))[order]
    n_p = int(is_p.sum())
    out = {}
    for b in budgets:
        k = int(round(b * len(y)))
        out[b] = float(is_p[:k].sum()) / max(n_p, 1)
    return out


def budget_for_recall(probs, y, prio_idx, target):
    """Smallest share of images to downlink to reach `target` recall of priority images."""
    score = torch.nan_to_num(probs[:, prio_idx].sum(1), nan=-1.0)
    order = torch.argsort(score, descending=True)
    is_p = torch.isin(y, torch.tensor(prio_idx, device=y.device))[order].float()
    if is_p.sum() == 0:
        return float("nan")
    cum = torch.cumsum(is_p, 0) / is_p.sum()
    k = int(torch.nonzero(cum >= target - 1e-9)[0]) + 1
    return k / len(y)


class Injector:
    def __init__(self, model):
        self.layers = target_layers(model)
        self.clean = [l.weight.detach().clone() for l in self.layers]
        self.lo = [w.min() for w in self.clean]
        self.hi = [w.max() for w in self.clean]
        # int8 per-tensor symmetric quantisation
        self.scale = [w.abs().max().clamp_min(1e-12) / 127 for w in self.clean]
        self.q = [torch.round(w / s).clamp(-127, 127).to(torch.int8)
                  for w, s in zip(self.clean, self.scale)]
        self.n_weights = sum(w.numel() for w in self.clean)

    def restore(self):
        for l, w in zip(self.layers, self.clean):
            l.weight.data.copy_(w)

    @staticmethod
    def _flip(flat_int, nbits, ber, gen):
        """XOR random bits of an integer view, in place. Returns number of flips."""
        n = flat_int.numel() * nbits
        k = int(np.random.default_rng(int(torch.randint(0, 2**31 - 1, (1,), generator=gen))).binomial(n, ber))
        if k == 0:
            return 0
        pos = torch.randint(0, n, (k,), generator=gen).to(flat_int.device)
        elem, bit = pos // nbits, pos % nbits
        one = torch.ones_like(bit, dtype=flat_int.dtype)
        mask = torch.bitwise_left_shift(one, bit.to(flat_int.dtype))
        flat_int[elem] = torch.bitwise_xor(flat_int[elem], mask)
        return k

    def apply(self, fmt, ber, gen):
        flips = 0
        for i, l in enumerate(self.layers):
            if fmt in ("fp32", "fp32_clip"):
                w = self.clean[i].clone().float().contiguous()
                flips += self._flip(w.view(-1).view(torch.int32), 32, ber, gen)
                if fmt == "fp32_clip":
                    w = torch.nan_to_num(w, nan=0.0, posinf=0.0, neginf=0.0)
                    w = w.clamp(self.lo[i], self.hi[i])
                l.weight.data.copy_(w)
            elif fmt == "int8":
                q = self.q[i].clone().contiguous()
                flips += self._flip(q.view(-1), 8, ber, gen)
                # -128 can appear after a flip: it is a legal int8 value, kept as is
                l.weight.data.copy_(q.float() * self.scale[i])
            else:
                raise ValueError(fmt)
        return flips


@torch.no_grad()
def run_fp32(model, xs, bs=512):
    model.eval()
    return torch.cat([model(xs[i:i + bs].float()).float().softmax(1) for i in range(0, len(xs), bs)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--split-csv", required=True)
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--model", default="mobilenet_v3_small")
    ap.add_argument("--priority", default="fsg,fss,fsf")
    ap.add_argument("--trials", type=int, default=100)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tag", default="baseline")
    ap.add_argument("--bers", default=",".join(map(str, BERS)))
    ap.add_argument("--formats", default=",".join(FORMATS))
    ap.add_argument("--limit", type=int, default=0, help="debug: use only N test images")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    sp, classes = load_split(a.data, a.split_csv, "split")
    test = sp["test"][: a.limit] if a.limit else sp["test"]
    xte, yte = to_tensor(test)
    xs = torch.cat([prep(xte[i:i + 256], dev).half() for i in range(0, len(xte), 256)])
    y = yte.to(dev)
    prio = [classes.index(c) for c in a.priority.split(",")]

    model = build(a.model, len(classes)).to(dev)
    model.load_state_dict(torch.load(a.ckpt, map_location=dev))
    model.eval()
    inj = Injector(model)
    gen = torch.Generator().manual_seed(1000 + a.seed)

    rows = []

    def record(fmt, ber, trial, flips, probs, t):
        bad = torch.isnan(probs).any(1)
        pred = torch.where(bad, torch.full_like(y, -1), probs.argmax(1))  # NaN output = wrong
        r = dict(tag=a.tag, seed=a.seed, format=fmt, ber=ber, trial=trial, flips=flips,
                 acc=float((pred == y).float().mean()),
                 nan_outputs=int(torch.isnan(probs).any(1).sum()), seconds=round(t, 3))
        for b, v in triage_recall(probs, y, prio).items():
            r[f"recall@{int(b*100)}"] = v
        rows.append(r)

    # clean references: fp32 and int8 without flips
    t0 = time.time()
    clean = run_fp32(model, xs)
    record("fp32", 0.0, -1, 0, clean, time.time() - t0)
    inj.apply("int8", 0.0, gen)
    record("int8", 0.0, -1, 0, run_fp32(model, xs), 0)
    inj.restore()
    extra = dict(classes=classes, priority=a.priority.split(","),
                 n_test=len(y), n_priority_test=int(torch.isin(y, torch.tensor(prio, device=dev)).sum()),
                 n_weights_injected=inj.n_weights,
                 budget_for_recall_90_clean=budget_for_recall(clean, y, prio, 0.9),
                 budget_for_recall_95_clean=budget_for_recall(clean, y, prio, 0.95))
    print(json.dumps(extra), flush=True)

    for fmt in a.formats.split(","):
        for ber in map(float, a.bers.split(",")):
            t1 = time.time()
            for t in range(a.trials):
                t2 = time.time()
                flips = inj.apply(fmt, ber, gen)
                record(fmt, ber, t, flips, run_fp32(model, xs), time.time() - t2)
                inj.restore()
            last = [r for r in rows if r["format"] == fmt and r["ber"] == ber]
            print(f"[{a.tag} s{a.seed}] {fmt} ber={ber:g} acc={np.mean([r['acc'] for r in last]):.4f} "
                  f"rec20={np.mean([r['recall@20'] for r in last]):.3f} ({time.time()-t1:.0f}s)", flush=True)

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    json.dump(extra, open(out.with_suffix(".json"), "w"), indent=2)


if __name__ == "__main__":
    main()
