"""Does the live arXiv API, queried as the skill says (au:<family> AND submittedDate from the day before the date to the day
after, every page), give each case the same records as its frozen verifiers/records/NNN.xml? Compares the candidates (the
frozen records first submitted in that window) and the digest. Takes the task folder (tasks/arxiv-daily-digest of a checkout)
as its argument and each case's people from its verifier's PEOPLE."""

import datetime
import importlib
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

T = sys.argv[1]
sys.path.insert(0, T + "/verifiers")
from digest import TASK, chosen, entries, in_areas, name_matches, name_tokens, on_date, people_areas, records  # noqa: E402

DATES = {"001": "2024-03-19", "002": "2024-03-12", "003": "2024-05-28", "004": "2024-02-08", "005": "2024-07-02"}
S = "{http://a9.com/-/spec/opensearch/1.1/}"
FIELDS = ("published", "title", "authors", "primary")
for case, date in DATES.items():
    day = datetime.date.fromisoformat(date)
    before, after = ((day + datetime.timedelta(n)).strftime("%Y%m%d") for n in (-1, 1))
    named = importlib.import_module(f"verifier_{case}").PEOPLE
    people = people_areas(named)
    live = {}
    for fam in sorted({name_tokens(n)[-1] for n, _ in people}):
        start = 0
        while True:
            url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": f"au:{fam} AND submittedDate:[{before}0000 TO {after}2359]", "start": start, "max_results": 500})
            root = ET.fromstring(urllib.request.urlopen(url, timeout=120).read())
            time.sleep(3)
            found = entries(root)
            start += len(found)
            for r in found:
                live[r["id"]] = r
            if not found or start >= int(root.find(S + "totalResults").text):
                break
    lo, hi = f"{day - datetime.timedelta(1)}", f"{day + datetime.timedelta(1)}"
    frozen = {r["id"]: r for r in records(TASK / f"verifiers/records/{case}.xml") if lo <= r["published"][:10] <= hi}
    changed = sorted(i for i in set(live) & set(frozen) if any(live[i][f] != frozen[i][f] for f in FIELDS))
    got = sorted(r["id"] for r in live.values() if on_date(r, date) and any(in_areas(r["primary"], a) and any(name_matches(x, n) for x in r["authors"]) for n, a in people))
    want = [r["id"] for r in chosen(case, date, named)]
    print(
        case, date,
        f"candidates live={len(live)} frozen={len(frozen)} only-live={sorted(set(live) - set(frozen))} only-frozen={sorted(set(frozen) - set(live))} fields-changed={changed}",
        "digest same" if got == want else f"digest DIFF live={got} frozen={want}",
        flush=True,
    )
