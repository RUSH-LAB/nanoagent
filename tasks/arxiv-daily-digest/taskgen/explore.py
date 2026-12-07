"""explore.py DATE(YYYYMMDD) Family1 Family2 ... : papers by family name submitted D-1..D+1 or updated on D; cached."""
import datetime
import json
import os
import sys
import time
from q import allq

d = datetime.date(int(sys.argv[1][:4]), int(sys.argv[1][4:6]), int(sys.argv[1][6:]))
lo, hi = (d - datetime.timedelta(1)).strftime("%Y%m%d"), (d + datetime.timedelta(1)).strftime("%Y%m%d")
D = d.strftime("%Y%m%d")
os.makedirs("cache", exist_ok=True)
for fam in sys.argv[2:]:
    path = f"cache/{D}_{fam}.json"
    if not os.path.exists(path):
        _, sub = allq(f"au:{fam} AND submittedDate:[{lo}0000 TO {hi}2359]")
        time.sleep(3)
        _, upd = allq(f"au:{fam} AND lastUpdatedDate:[{D}0000 TO {D}2359]")
        time.sleep(3)
        seen = {}
        for r in sub + upd:
            seen[r["id"]] = r
        json.dump(list(seen.values()), open(path, "w"), indent=1)
    rows = json.load(open(path))
    print(f"== {fam}: {len(rows)}")
    for r in sorted(rows, key=lambda r: r["pub"]):
        names = [a for a in r["authors"] if fam.lower() in a.lower()]
        tag = "ON" if r["pub"][:10].replace("-", "") == D else "  "
        print(tag, r["id"][21:], r["pub"][:16], r["upd"][:10], r["prim"], "|", "; ".join(names), "|", r["title"][:50])
