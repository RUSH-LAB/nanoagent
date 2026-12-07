"""collide.py FROM TO Family...: days where one given+family name shows up with different middle parts (or initial only)."""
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
    byday = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in recs:
        for a in r["authors"]:
            t = D.name_tokens(a)
            if len(t) > 1 and t[-1] == fam.lower():
                byday[r["published"][:10]][t[0]].add((" ".join(t[1:-1]), r["id"], r["primary"], a))
    for day, givens in sorted(byday.items()):
        for given, forms in givens.items():
            middles = {f[0] for f in forms}
            if len(middles) > 1 and len(given) > 1:
                print(fam, day, given, sorted(forms, key=lambda f: f[0]))
