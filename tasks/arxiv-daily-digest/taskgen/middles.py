"""In each case's records, (given, family) pairs that appear on the date both with and without middle names (cs/stat/eess)."""
from pathlib import Path
import collections
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifiers"))
import digest as D
from fetch_records import DATES

for case, date in DATES.items():
    forms = collections.defaultdict(set)
    for r in D.records(D.TASK / f"use-cases/files/{case}/arxiv_records.xml"):
        if not D.on_date(r, date):
            continue
        for a in r["authors"]:
            t = D.name_tokens(a)
            if len(t) > 1 and len(t[0]) > 1:
                forms[(t[0], t[-1])].add((" ".join(t[1:-1]), a, r["id"], r["primary"], r["version"]))
    for key, f in sorted(forms.items()):
        mids = {x[0] for x in f}
        if "" in mids and len(mids) > 1:
            print(case, key, sorted(f))
