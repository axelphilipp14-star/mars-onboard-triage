"""R2 leakage check for DoMars16k.

File names look like  B06_011958_1425_XN_37S229W_CX2867_CY525.jpg
  - first 5 fields = the CTX product ID (the large source image)
  - CX / CY       = centre of the 200x200 px patch inside that source image

Two kinds of leakage are measured:
  1. source-level: the same CTX image contributes patches to two splits
  2. pixel-level: two patches from different splits overlap on the ground
     (same CTX image, |dx| < 200 and |dy| < 200 px)

Usage: python src/check_leakage.py <path/to/data> [out.json]
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PATCH = 200
PAT = re.compile(r"^(?P<ctx>.+)_CX(?P<cx>\d+)_CY(?P<cy>\d+)\.(jpg|png)$")


def load(root: Path):
    rows = []
    for split in ("train", "val", "test"):
        for f in sorted((root / split).rglob("*")):
            m = PAT.match(f.name)
            if not m:
                continue
            rows.append(dict(split=split, cls=f.parent.name, ctx=m["ctx"],
                             cx=int(m["cx"]), cy=int(m["cy"]), file=f.name))
    return rows


def main():
    root = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    rows = load(root)
    by_split = defaultdict(set)
    for r in rows:
        by_split[r["split"]].add(r["ctx"])
    ctx_all = set().union(*by_split.values())

    pairs = {}
    for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
        pairs[f"{a}&{b}"] = len(by_split[a] & by_split[b])

    test_rows = [r for r in rows if r["split"] == "test"]
    test_in_train_ctx = sum(r["ctx"] in by_split["train"] for r in test_rows)

    # pixel overlap between a test patch and any train patch
    train_by_ctx = defaultdict(list)
    for r in rows:
        if r["split"] == "train":
            train_by_ctx[r["ctx"]].append((r["cx"], r["cy"]))
    overlap = 0
    max_area = []
    for r in test_rows:
        best = 0.0
        for cx, cy in train_by_ctx.get(r["ctx"], []):
            dx, dy = abs(cx - r["cx"]), abs(cy - r["cy"])
            if dx < PATCH and dy < PATCH:
                best = max(best, (PATCH - dx) * (PATCH - dy) / PATCH**2)
        if best > 0:
            overlap += 1
            max_area.append(best)

    # exact duplicates of position across splits
    pos = defaultdict(set)
    for r in rows:
        pos[(r["ctx"], r["cx"], r["cy"])].add(r["split"])
    dup_cross = sum(len(s) > 1 for s in pos.values())

    res = dict(
        n_samples=len(rows),
        n_per_split={s: sum(r["split"] == s for r in rows) for s in ("train", "val", "test")},
        n_ctx_total=len(ctx_all),
        n_ctx_per_split={s: len(v) for s, v in by_split.items()},
        ctx_shared_between_splits=pairs,
        test_patches_whose_ctx_is_in_train=test_in_train_ctx,
        test_patches_overlapping_a_train_patch=overlap,
        overlap_fraction_median=(sorted(max_area)[len(max_area) // 2] if max_area else 0),
        overlap_ge_50pct=sum(a >= 0.5 for a in max_area),
        same_position_in_two_splits=dup_cross,
        R2_threshold="0 CTX images shared between splits",
        R2_pass=all(v == 0 for v in pairs.values()),
    )
    txt = json.dumps(res, indent=2)
    print(txt)
    if out:
        out.write_text(txt + "\n")


if __name__ == "__main__":
    main()
