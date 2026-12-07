"""near.py <facts.json> <date> Name...: authors close to each name (same family, given equal or initial), with date/area info."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifiers"))
import digest as D

records = json.load(open(sys.argv[1]))
date = sys.argv[2]
for person in sys.argv[3:]:
    p = D.name_tokens(person)
    print("==", person)
    for r in sorted(records, key=lambda r: r["published"]):
        for a in r["authors"]:
            t = D.name_tokens(a)
            if len(t) > 1 and t[-1] == p[-1] and t[0][0] == p[0][0]:
                tag = "ON " if r["published"][:10] == date else ("UPD" if r["updated"][:10] == date else "   ")
                print(" ", tag, "M" if D.name_matches(a, person) else " ", r["id"], f"v{r['version']}", r["published"][:16], r["updated"][:10], r["primary"], r["categories"], "|", a, "|", r["title"][:40])
