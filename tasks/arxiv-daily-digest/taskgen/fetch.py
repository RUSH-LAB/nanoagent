"""fetch.py <watchlist.csv> <YYYY-MM-DD> <out.json>: the facts fetch_facts.py would write, with a per-query cache."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifiers"))
import digest as D
import fetch_facts as F

os.makedirs("qcache", exist_ok=True)


def cached(search):
    path = "qcache/" + hashlib.md5(search.encode()).hexdigest() + ".json"
    if not os.path.exists(path):
        json.dump(F.query(search), open(path, "w"))
    return json.load(open(path))


day = datetime.date.fromisoformat(sys.argv[2])
before, after, on = ((day + datetime.timedelta(days)).strftime("%Y%m%d") for days in (-1, 1, 0))
records = {}
for family in sorted({D.name_tokens(n)[-1] for n, _ in D.watchlist(sys.argv[1])}):
    for search in (f"au:{family} AND submittedDate:[{before}0000 TO {after}2359]", f"au:{family} AND lastUpdatedDate:[{on}0000 TO {on}2359]"):
        for r in cached(search):
            records[r["id"]] = r
json.dump(sorted(records.values(), key=lambda r: r["id"]), open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
print(len(records), "records")
