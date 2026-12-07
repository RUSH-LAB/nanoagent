"""collide2.py FROM TO Family...: days where a full given name appears with its initial-only form, or accented and plain spellings."""
from pathlib import Path
import collections
import hashlib
import json
import os
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifiers"))
import digest as D
import fetch_facts as F


def cached(search):
    path = "qcache/" + hashlib.md5(search.encode()).hexdigest() + ".json"
    if not os.path.exists(path):
        json.dump(F.query(search), open(path, "w"))
    return json.load(open(path))


lo, hi = sys.argv[1], sys.argv[2]
for fam in sys.argv[3:]:
    recs = cached(f"au:{fam} AND submittedDate:[{lo}0000 TO {hi}2359]")
    byday = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in recs:
        for a in r["authors"]:
            t = D.name_tokens(a)
            if len(t) > 1 and t[-1] == D.name_tokens(fam)[-1]:
                byday[r["published"][:10]][t[0][0]].append((t[0], " ".join(t[1:-1]), r["id"], r["primary"], a))
    for day, groups in sorted(byday.items()):
        for initial, forms in groups.items():
            fulls = {f[0] for f in forms if len(f[0]) > 1}
            inits = [f for f in forms if len(f[0]) == 1]
            raw = {f[4] for f in forms if len(f[0]) > 1}
            accent = any(not a.isascii() for a in raw) and any(a.isascii() for a in raw) and len(fulls) == 1
            if (fulls and inits and len(fulls) <= 2) or accent:
                print(fam, day, sorted(set((f[4], f[2], f[3]) for f in forms)))
