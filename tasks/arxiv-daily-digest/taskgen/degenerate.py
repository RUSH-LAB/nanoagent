"""No-degenerate check on the candidates a skill-following agent sees: for each case, the frozen records first submitted from
the day before the date to the day after (what au:<family> AND submittedDate over that window returns), and for each
plausible mistake, whether it changes the case's result (answer lines or saved folders/PDF versions)."""

import datetime
import sys
from zoneinfo import ZoneInfo

T = sys.argv[1]  # the task folder, tasks/arxiv-daily-digest of a checkout
sys.path.insert(0, T + "/verifiers")
import importlib  # noqa: E402
import json  # noqa: E402

import digest as D  # noqa: E402

DATES = {"001": "2024-03-19", "002": "2024-03-12", "003": "2024-05-28", "004": "2024-02-08", "005": "2024-07-02"}
FIRST = json.load(open(T + "/verifiers/first_versions.json"))


def tok(a):
    return D.name_tokens(a)


def right_name(a, p):
    return D.name_matches(a, p)


def et(r, d):
    t = datetime.datetime.fromisoformat(r["published"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    return t.date().isoformat() == d


def nofold(a, p):
    x, y = a.lower().replace(".", "").split(), p.lower().replace(".", "").split()
    return len(x) > 1 and x[0] == y[0] and x[-1] == y[-1] and (not x[1:-1] or [w[0] for w in x[1:-1]] == [w[0] for w in y[1:-1]])


MISTAKES = {
    "date in US Eastern, not UTC": dict(on_date=et),
    "counts a revision on the date": dict(on_date=lambda r, d: D.on_date(r, d) or r["updated"][:10] == d),
    "family name only": dict(name=lambda a, p: len(tok(a)) > 1 and tok(a)[-1] == tok(p)[-1]),
    "ignores middle initials": dict(name=lambda a, p: len(tok(a)) > 1 and tok(a)[0] == tok(p)[0] and tok(a)[-1] == tok(p)[-1]),
    "given-name initial is enough": dict(name=lambda a, p: right_name(a, p) or (len(tok(a)) > 1 and tok(a)[0][0] == tok(p)[0][0] and len(tok(a)[0]) == 1 and tok(a)[-1] == tok(p)[-1])),
    "requires the middle initial": dict(name=lambda a, p: right_name(a, p) and len(tok(a)) == len(tok(p))),
    "no accent/hyphen folding": dict(name=nofold),
    "ignores areas": dict(areas=lambda c, a: True),
    "exact category only (no archive)": dict(areas=lambda c, a: c in a),
    "areas of any person named": dict(any_person_areas=True),
    "machine learning also means stat.ML": dict(words={"machine learning": ["cs.LG", "stat.ML"]}),
    "statistical machine learning as cs.LG": dict(words={"statistical machine learning": ["cs.LG"]}),
    "computer vision also means eess.IV": dict(words={"computer vision": ["cs.CV", "eess.IV"]}),
    "electrical engineering as eess.SP only": dict(words={"electrical engineering": ["eess.SP"]}),
    "computational linguistics also cs.AI": dict(words={"computational linguistics": ["cs.CL", "cs.AI"]}),
    "counts cross-listed categories": dict(cross=True),
    "lists a paper once per match": dict(dup=True),
    "latest version's title/authors": dict(latest_meta=True),
    "latest version's PDF": dict(latest_pdf=True),
    "folder from the last author": dict(last_author=True),
}


def result(case, date, on_date=D.on_date, name=right_name, areas=D.in_areas, any_person_areas=False, cross=False, dup=False, latest_meta=False, latest_pdf=False, last_author=False, words=None):
    day = datetime.date.fromisoformat(date)
    lo, hi = f"{day - datetime.timedelta(1)}", f"{day + datetime.timedelta(1)}"
    table = {w: [c] for w, c in D.AREAS.items()} | (words or {})
    people = [(n, [c for f in fields for c in table[f]]) for n, fields in importlib.import_module(f"verifier_{case}").PEOPLE]
    all_areas = sorted({x for _, a in people for x in a})
    lines, files = [], []
    for r in sorted(D.records(f"{T}/verifiers/records/{case}.xml"), key=lambda r: r["id"]):
        if not lo <= r["published"][:10] <= hi or not on_date(r, date):
            continue
        cats = r["categories"] if cross else [r["primary"]]
        hits = [n for n, a in people if any(areas(c, all_areas if any_person_areas else a) for c in cats) and any(name(x, n) for x in r["authors"])]
        if not hits:
            continue
        meta = r if latest_meta or r["id"] not in FIRST else {**r, **FIRST[r["id"]]}
        for _ in hits if dup else hits[:1]:
            lines.append((r["id"], D.title_line(meta["title"]), tuple(meta["authors"])))
        first = {**meta, "authors": meta["authors"][::-1]} if last_author else meta
        files.append((D.folder(first, date), r["version"] if latest_pdf else 1))
    return lines, files


rows = {}
for case, date in DATES.items():
    base = result(case, date)
    rows[case] = {m: result(case, date, **kw) != base for m, kw in MISTAKES.items()}
    print(case, date, len(base[0]), "papers")
print(f"{"mistake":40} " + " ".join(rows))
for m in MISTAKES:
    print(f"{m:40} " + " ".join("  X" if rows[c][m] else "  ." for c in rows))
