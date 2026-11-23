"""Site-level split of DoMars16k (AN-002): CTX images of the same place on Mars go to ONE split.

Why: the source-image split (make_group_split.py) still let the same terrain appear in train and
test when the orbiter imaged one site twice (independent review, 23/11/2026).

Site of a CTX image = the rounded centre tag in its product id (e.g. 14S231W).
Two sites are merged into one group when their centres are within MAX_DLAT degrees of latitude
and MAX_DLON degrees of longitude (CTX strips are ~30 km wide and up to ~160 km long, roughly
north-south, so latitude gets the larger window). Groups are merged transitively (union-find).
Then the same constrained search as make_group_split.py assigns whole groups to train/val/test,
~70/20/10 per class.

Usage: python src/make_site_split.py <path/to/data> <out.csv> [seed]
"""
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from check_leakage import load  # noqa: E402

TARGET = {"train": 0.70, "val": 0.20, "test": 0.10}
MIN_TEST_GROUPS = 2
MIN_TEST_SAMPLES = 40
RESTARTS = 60
MAX_DLAT, MAX_DLON = 3, 1


def site_tag(ctx):
    return ctx.split("_")[4]


def latlon(tag):
    m = re.match(r"(\d+)([NS])(\d+)([EW])$", tag)
    lat = int(m[1]) * (1 if m[2] == "N" else -1)
    lon = (int(m[3]) * (1 if m[4] == "E" else -1)) % 360
    return lat, lon


def site_groups(ctxs):
    tags = sorted({site_tag(c) for c in ctxs})
    par = {t: t for t in tags}

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for i, a in enumerate(tags):
        la, oa = latlon(a)
        for b in tags[i + 1:]:
            lb, ob = latlon(b)
            d = min(abs(oa - ob), 360 - abs(oa - ob))
            if abs(la - lb) <= MAX_DLAT and d <= MAX_DLON:
                par[f(a)] = f(b)
    return {c: f(site_tag(c)) for c in ctxs}


def score(assign, cls_grp, cls_n):
    worst, total = 0.0, 0.0
    for c, cnt in cls_grp.items():
        per = Counter()
        g_in_test = 0
        for g, k in cnt.items():
            per[assign[g]] += k
            g_in_test += assign[g] == "test"
        pen = max(0, MIN_TEST_GROUPS - g_in_test) + max(0, MIN_TEST_SAMPLES - per["test"]) / 10 \
            + max(0, MIN_TEST_SAMPLES - per["val"]) / 10
        total += 100 * pen
        for s, t in TARGET.items():
            d = abs(per[s] / cls_n[c] - t)
            total += d
            worst = max(worst, d)
    return total + 5 * worst


def search(cls_grp, cls_n, groups, seed):
    rng = random.Random(seed)
    splits = list(TARGET)
    best, best_s = None, float("inf")
    for _ in range(RESTARTS):
        assign = {g: rng.choices(splits, weights=[TARGET[s] for s in splits])[0] for g in groups}
        cur = score(assign, cls_grp, cls_n)
        improved = True
        while improved:
            improved = False
            order = groups[:]
            rng.shuffle(order)
            for g in order:
                old = assign[g]
                for s in splits:
                    if s == old:
                        continue
                    assign[g] = s
                    sc = score(assign, cls_grp, cls_n)
                    if sc < cur - 1e-9:
                        cur, old, improved = sc, s, True
                    else:
                        assign[g] = old
        if cur < best_s:
            best, best_s = dict(assign), cur
    return best, best_s


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    rows = load(root)
    grp = site_groups(sorted({r["ctx"] for r in rows}))
    cls_grp = defaultdict(Counter)
    for r in rows:
        cls_grp[r["cls"]][grp[r["ctx"]]] += 1
    cls_n = {c: sum(v.values()) for c, v in cls_grp.items()}
    groups = sorted(set(grp.values()))
    best, best_s = search(cls_grp, cls_n, groups, seed)
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "cls", "ctx", "site_group", "orig_split", "split"])
        for r in sorted(rows, key=lambda r: (r["cls"], r["file"])):
            w.writerow([r["file"], r["cls"], r["ctx"], grp[r["ctx"]], r["split"], best[grp[r["ctx"]]]])
    n_split = Counter(best[grp[r["ctx"]]] for r in rows)
    print(f"groups={len(groups)} score={best_s:.3f} constraints_met={best_s < 100} "
          + " ".join(f"{s}={n_split[s]}" for s in TARGET))
    for c in sorted(cls_grp):
        per = Counter()
        for g, k in cls_grp[c].items():
            per[best[g]] += k
        print(c, " ".join(f"{s}={per[s] / cls_n[c]:.2f}" for s in TARGET),
              "test_groups=", sum(best[g] == "test" for g in cls_grp[c]))


if __name__ == "__main__":
    main()
