"""design.py <facts.json> <watchlist.csv> <YYYY-MM-DD>: the digest and which plausible mistakes change it."""
from pathlib import Path
import datetime
import json
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifiers"))
import digest as D

records = json.load(open(sys.argv[1]))
people = D.watchlist(sys.argv[2])
date = sys.argv[3]


def run(on_date=D.on_date, name_matches=D.name_matches, in_areas=D.in_areas, cats=lambda r: [r["primary"]], dup=False, latest=False, idmonth=False):
    out = []
    for r in sorted(records, key=lambda r: r["id"]):
        if not on_date(r, date):
            continue
        if idmonth and r["id"][:4] != date[2:4] + date[5:7]:
            continue
        hits = [n for n, areas in people if any(in_areas(c, areas) for c in cats(r)) and any(name_matches(a, n) for a in r["authors"])]
        for _ in hits[: (len(hits) if dup else 1)]:
            out.append((r["id"], r["version"] if latest else 1, D.title_line(r["title"]), tuple(r["authors"])))
    return out


def et(r, d):
    t = datetime.datetime.fromisoformat(r["published"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    return t.date().isoformat() == d


def tok(a):
    return D.name_tokens(a)


mutations = {
    "ET date": dict(on_date=et),
    "count revisions": dict(on_date=lambda r, d: D.on_date(r, d) or r["updated"][:10] == d),
    "family only": dict(name_matches=lambda a, p: len(tok(a)) > 1 and tok(a)[-1] == tok(p)[-1]),
    "ignore middle": dict(name_matches=lambda a, p: len(tok(a)) > 1 and tok(a)[0] == tok(p)[0] and tok(a)[-1] == tok(p)[-1]),
    "initial given ok": dict(name_matches=lambda a, p: D.name_matches(a, p) or (len(tok(a)) > 1 and len(tok(a)[0]) == 1 and tok(a)[0] == tok(p)[0][0] and tok(a)[-1] == tok(p)[-1])),
    "middle must be present": dict(name_matches=lambda a, p: D.name_matches(a, p) and len(tok(a)) == len(tok(p))),
    "no accent/hyphen fold": dict(name_matches=lambda a, p: (lambda x, y: len(x) > 1 and x[0] == y[0] and x[-1] == y[-1] and (not x[1:-1] or [w[0] for w in x[1:-1]] == [w[0] for w in y[1:-1]]))(a.lower().replace(".", "").split(), p.lower().replace(".", "").split())),
    "ignore areas": dict(in_areas=lambda c, areas: True),
    "any category": dict(cats=lambda r: r["categories"]),
    "listed twice": dict(dup=True),
    "latest pdf": dict(latest=True),
    "id month only": dict(idmonth=True),
}
base = run()
print(f"{len(base)} papers")
for p in base:
    print(" ", p[0], "|", p[2][:70], "|", "; ".join(p[3])[:120])
for name, kw in mutations.items():
    got = run(**kw)
    diff = sorted(set(got) ^ set(base), key=str)
    flag = "CHANGES" if got != base else "same   "
    extra = [d[0] + (" +" if d in got else " -") for d in diff]
    if name == "listed twice" and got != base:
        extra = [x[0] for x in got if got.count(x) > 1][:3]
    if name == "latest pdf":
        extra = [x[0] + f"v{x[1]}" for x in got if x[1] > 1]
    print(f"{flag} {name:22} {' '.join(extra)[:150]}")
