"""Independent R2 check on a split CSV (columns file, cls, ctx, split).
Fails (exit 1) if any CTX image appears in two splits or any file is missing/duplicated."""
import csv, json, sys
from collections import defaultdict, Counter
rows = list(csv.DictReader(open(sys.argv[1])))
files = Counter(r["file"] for r in rows)
ctx_splits = defaultdict(set)
for r in rows:
    ctx_splits[r["ctx"]].add(r["split"])
shared = sorted(c for c, s in ctx_splits.items() if len(s) > 1)
res = dict(n_rows=len(rows), duplicated_files=sum(v > 1 for v in files.values()),
           n_ctx=len(ctx_splits), ctx_in_more_than_one_split=len(shared),
           n_per_split=Counter(r["split"] for r in rows),
           R2_pass=not shared and len(rows) == 16150 and all(v == 1 for v in files.values()))
print(json.dumps(res, indent=2))
if len(sys.argv) > 2:
    open(sys.argv[2], "w").write(json.dumps(res, indent=2) + "\n")
sys.exit(0 if res["R2_pass"] else 1)
