"""Independent R2' check (site level) on a split CSV with columns file, cls, ctx, split.
Recomputes site tags from the CTX ids itself (does not trust the site_group column).
Fails (exit 1) if a CTX image, a site tag, or two sites closer than the merge window
(|dlat| <= 3, |dlon| <= 1 degree) appear in different splits, or if files are missing/duplicated."""
import csv
import json
import re
import sys
from collections import Counter, defaultdict

rows = list(csv.DictReader(open(sys.argv[1])))


def tag(ctx):
    return ctx.split("_")[4]


def latlon(t):
    m = re.match(r"(\d+)([NS])(\d+)([EW])$", t)
    return int(m[1]) * (1 if m[2] == "N" else -1), (int(m[3]) * (1 if m[4] == "E" else -1)) % 360


files = Counter(r["file"] for r in rows)
ctx_s, tag_s = defaultdict(set), defaultdict(set)
for r in rows:
    ctx_s[r["ctx"]].add(r["split"])
    tag_s[tag(r["ctx"])].add(r["split"])
near = 0
tags = sorted(tag_s)
for i, a in enumerate(tags):
    la, oa = latlon(a)
    for b in tags[i + 1:]:
        lb, ob = latlon(b)
        d = min(abs(oa - ob), 360 - abs(oa - ob))
        if abs(la - lb) <= 3 and d <= 1 and tag_s[a] != tag_s[b]:
            near += 1
res = dict(n_rows=len(rows), duplicated_files=sum(v > 1 for v in files.values()),
           ctx_in_more_than_one_split=sum(len(s) > 1 for s in ctx_s.values()),
           site_tags_in_more_than_one_split=sum(len(s) > 1 for s in tag_s.values()),
           neighbouring_sites_in_different_splits=near,
           n_per_split=Counter(r["split"] for r in rows))
res["R2_site_pass"] = (len(rows) == 16150 and res["duplicated_files"] == 0 and res["ctx_in_more_than_one_split"] == 0
                       and res["site_tags_in_more_than_one_split"] == 0 and near == 0)
print(json.dumps(res, indent=2))
if len(sys.argv) > 2:
    open(sys.argv[2], "w").write(json.dumps(res, indent=2) + "\n")
sys.exit(0 if res["R2_site_pass"] else 1)
