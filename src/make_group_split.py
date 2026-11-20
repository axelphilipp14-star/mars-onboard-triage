"""Build a leakage-free split of DoMars16k: every CTX source image goes to ONE split.

Target: ~70/20/10 (train/val/test) of samples, for EACH class, as in the original
paper, with at least MIN_TEST_CTX source images and MIN_TEST_SAMPLES patches per
class in test. Random restarts + local search (move one CTX image at a time while the score
improves); constraints enter as large penalties; deterministic (seed).

Usage: python src/make_group_split.py <path/to/data> <out.csv> [seed]
"""
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from check_leakage import load  # noqa: E402

TARGET = {"train": 0.70, "val": 0.20, "test": 0.10}
MIN_TEST_CTX = 3
MIN_TEST_SAMPLES = 50
RESTARTS = 40


def score(assign, cls_ctx, cls_n):
    worst = 0.0
    total = 0.0
    for c, cnt in cls_ctx.items():
        per = Counter()
        ctx_in_test = 0
        for ctx, k in cnt.items():
            per[assign[ctx]] += k
            ctx_in_test += assign[ctx] == "test"
        pen = max(0, MIN_TEST_CTX - ctx_in_test) + max(0, MIN_TEST_SAMPLES - per["test"]) / 10 \
            + max(0, MIN_TEST_SAMPLES - per["val"]) / 10
        total += 100 * pen
        for s, t in TARGET.items():
            d = abs(per[s] / cls_n[c] - t)
            total += d
            worst = max(worst, d)
    return total + 5 * worst


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    rows = load(root)
    cls_ctx = defaultdict(Counter)
    for r in rows:
        cls_ctx[r["cls"]][r["ctx"]] += 1
    cls_n = {c: sum(v.values()) for c, v in cls_ctx.items()}
    ctx_n = Counter(r["ctx"] for r in rows)
    ctxs = sorted(ctx_n)
    n = len(rows)

    rng = random.Random(seed)
    splits = list(TARGET)
    best, best_s = None, float("inf")
    for _ in range(RESTARTS):
        assign = {c: rng.choices(splits, weights=[TARGET[s] for s in splits])[0] for c in ctxs}
        cur = score(assign, cls_ctx, cls_n)
        improved = True
        while improved:
            improved = False
            order = ctxs[:]
            rng.shuffle(order)
            for ctx in order:
                old_s = assign[ctx]
                for s in splits:
                    if s == old_s:
                        continue
                    assign[ctx] = s
                    sc = score(assign, cls_ctx, cls_n)
                    if sc < cur - 1e-9:
                        cur, old_s, improved = sc, s, True
                    else:
                        assign[ctx] = old_s
        if cur < best_s:
            best, best_s = dict(assign), cur
    if best_s >= 100:
        print("WARNING: constraints not met, penalty in score")

    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "cls", "ctx", "orig_split", "split"])
        for r in rows:
            w.writerow([r["file"], r["cls"], r["ctx"], r["split"], best[r["ctx"]]])

    print(f"seed={seed} score={best_s:.4f}")
    print("cls   train  val  test  test_ctx")
    for c in sorted(cls_ctx):
        per, tc = Counter(), 0
        for ctx, k in cls_ctx[c].items():
            per[best[ctx]] += k
            tc += best[ctx] == "test"
        print(f"{c}  {per['train']/cls_n[c]:.2f}  {per['val']/cls_n[c]:.2f}  {per['test']/cls_n[c]:.2f}  {tc}")
    tot = Counter(best[r["ctx"]] for r in rows)
    print("total", {k: round(v / n, 3) for k, v in tot.items()})


if __name__ == "__main__":
    main()
