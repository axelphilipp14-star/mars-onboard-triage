"""Phase E: export the data for the replay demo (real test images, real model outputs).

Takes the flight model (E4 recipe, INT8 weights), a sample of test-split patches
(site-level split), and runs it under a few sourced radiation scenarios, one seeded trial each.
Writes demo.json: per image a small JPEG (base64), the true class, and for each scenario
the predicted class and the priority score used to order the downlink queue.

Usage:
  python demo_export.py --data DIR --split-csv CSV --ckpt last.pt --n 240 --out demo.json
"""
import argparse
import base64
import io
import json
import random
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from train import build, load_split, to_tensor, prep  # noqa: E402
from faults import Injector, run_fp32, triage_recall  # noqa: E402

NAMES = {"aec": "Aeolian curved", "ael": "Aeolian straight", "cli": "Cliff", "cra": "Crater",
         "fse": "Slope streaks", "fsf": "Channel", "fsg": "Gullies", "fss": "Mass wasting",
         "mix": "Mixed terrain", "rid": "Ridge", "rou": "Rough terrain", "sfe": "Mounds",
         "sfx": "Crater field", "smo": "Smooth terrain", "tex": "Textured terrain"}
B = 2 ** 31
SCENARIOS = [  # (id, label, format, BER) — BER from SOHO SSR counts (arXiv:1505.07952), per bit = SEU/min * min / 2^31
    ("clean", "No radiation", "int8", 0.0),
    ("quiet_1d", "Quiet Sun, memory scrubbed daily", "int8", 1.3 * 1440 / B),
    ("storm_1h", "Worst day in SOHO's record (14 Jul 2000), scrubbed hourly", "int8", 33 * 60 / B),
    ("storm_24h", "Same day, scrubbed once a day", "int8", 33 * 1440 / B),
    ("fp32_storm_1h", "Same storm, hourly scrub, unprotected FP32 weights", "fp32", 33 * 60 / B),
]


def thumb(path, size=96):
    im = Image.open(path).convert("L").resize((size, size), Image.BILINEAR)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=70)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--split-csv", required=True)
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--model", default="mobilenet_v3_small")
    ap.add_argument("--priority", default="fsg,fse,fss")
    ap.add_argument("--n", type=int, default=240)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    sp, classes = load_split(a.data, a.split_csv, "split")
    test = sp["test"]
    rng = random.Random(a.seed)
    sample = rng.sample(test, min(a.n, len(test)))
    xte, yte = to_tensor(sample)
    xs = torch.cat([prep(xte[i:i + 256], dev).half() for i in range(0, len(xte), 256)])
    y = yte.to(dev)
    prio = [classes.index(c) for c in a.priority.split(",")]

    model = build(a.model, len(classes)).to(dev)
    model.load_state_dict(torch.load(a.ckpt, map_location=dev))
    model.eval()
    inj = Injector(model)
    gen = torch.Generator().manual_seed(4242)

    scen_out = []
    per_img = [dict(true=classes[c], true_name=NAMES.get(classes[c], classes[c]),
                    priority=classes[c] in a.priority.split(","), file=fn, img=thumb(p), pred={}, score={})
               for (p, c, fn) in sample]
    for sid, label, fmt, ber in SCENARIOS:
        flips = inj.apply(fmt, ber, gen)
        probs = run_fp32(model, xs)
        inj.restore()
        bad = torch.isnan(probs).any(1)
        pred = torch.where(bad, torch.full_like(y, -1), probs.argmax(1))
        score = torch.nan_to_num(probs[:, prio].sum(1), nan=-1.0)
        acc = float((pred == y).float().mean())
        rec = triage_recall(probs, y, prio)
        scen_out.append(dict(id=sid, label=label, format=fmt, ber=ber, flips=flips, acc=acc,
                             nan_images=int(bad.sum()), recall={str(int(k * 100)): v for k, v in rec.items()}))
        for i, d in enumerate(per_img):
            k = int(pred[i])
            d["pred"][sid] = "NaN" if k < 0 else classes[k]
            d["score"][sid] = round(float(score[i]), 4)
        print(f"{sid}: flips={flips} acc={acc:.3f} rec20={rec[0.2]:.3f} nan={int(bad.sum())}", flush=True)

    out = dict(meta=dict(
        title="Mars on-board triage — replay demo",
        model=f"{a.model}, E4′ (site split) + 10 epochs with INT8 weights (recipe), INT8 weights in flight",
        n_images=len(per_img), n_priority=sum(d["priority"] for d in per_img),
        priority_classes=[f"{c} ({NAMES[c]})" for c in a.priority.split(",")],
        data="DoMars16k test-split patches, site-level split (CTX images of the same place on Mars kept in one split). Wilhelm et al., Remote Sensing 2020, doi:10.3390/rs12233981, CC BY 4.0. Thumbnails 96 x 96 px redistributed under CC BY 4.0",
        rates="Upset rates derived from the 1990s memory of SOHO at L1 (Curdt & Fleck, arXiv:1505.07952), not measured in Mars orbit; per bit computed by us; weights assumed stored without error correction between scrubs",
        note="One seeded random trial per scenario (the campaign averages 3 seeds x 200 trials).",
        names=NAMES), scenarios=scen_out, images=per_img)
    Path(a.out).write_text(json.dumps(out))
    print("wrote", a.out, Path(a.out).stat().st_size, "bytes")


if __name__ == "__main__":
    main()
