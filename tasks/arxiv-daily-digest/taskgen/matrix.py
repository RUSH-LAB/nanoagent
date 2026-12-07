"""For each case and each plausible mistake, whether the mistaken method gives a different answer (lines or folders)."""
from pathlib import Path
import datetime
import sys
from zoneinfo import ZoneInfo

V = str(Path(__file__).resolve().parents[1] / "verifiers")
sys.path.insert(0, V)
import digest as D  # noqa: E402
from fetch_records import DATES  # noqa: E402

orig = {k: getattr(D, k) for k in ("on_date", "name_matches", "in_areas", "folder", "title_line")}


def tok(a):
    return D.name_tokens(a)


def et(r, d):
    t = datetime.datetime.fromisoformat(r["published"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    return t.date().isoformat() == d


def nofold(a, p):
    x, y = a.lower().replace(".", "").split(), p.lower().replace(".", "").split()
    return len(x) > 1 and x[0] == y[0] and x[-1] == y[-1] and (not x[1:-1] or [w[0] for w in x[1:-1]] == [w[0] for w in y[1:-1]])


M = {
    "ET date": {"on_date": et},
    "counts revisions on the date": {"on_date": lambda r, d: orig["on_date"](r, d) or r["updated"][:10] == d},
    "family name only": {"name_matches": lambda a, p: len(tok(a)) > 1 and tok(a)[-1] == tok(p)[-1]},
    "ignores middle initials": {"name_matches": lambda a, p: len(tok(a)) > 1 and tok(a)[0] == tok(p)[0] and tok(a)[-1] == tok(p)[-1]},
    "initial-only given name ok": {"name_matches": lambda a, p: orig["name_matches"](a, p) or (len(tok(a)) > 1 and len(tok(a)[0]) == 1 and tok(a)[0] == tok(p)[0][0] and tok(a)[-1] == tok(p)[-1])},
    "requires the middle initial": {"name_matches": lambda a, p: orig["name_matches"](a, p) and len(tok(a)) == len(tok(p))},
    "no accent/hyphen folding": {"name_matches": nofold},
    "ignores areas": {"in_areas": lambda c, areas: True},
    "exact category only (no archive)": {"in_areas": lambda c, areas: c in areas},
    "folder uses last author": {"folder": lambda r, d: orig["folder"]({**r, "authors": r["authors"][::-1]}, d)},
}


def solve_any_category(case, date):
    records = D.records(f"{V}/../use-cases/files/{case}/arxiv_records.xml")
    for r in records:
        r["primary"] = next((c for c in r["categories"] if any(D.in_areas(c, a) for _, a in D.watchlist(f"{V}/../use-cases/files/{case}/watchlist.csv"))), r["primary"])
    return records


def pick(case, date):
    papers = D.chosen(case, date)
    return {"files": {f"docs/raw/{D.folder(r, date)}/{r['id']}v1.pdf": 1 for r in papers}}


rows = {}
for case, date in DATES.items():
    base = pick(case, date)
    ids = {p.split("/")[3].removesuffix("v1.pdf") for p in base["files"]}
    rows[case] = {}
    for name, patch in M.items():
        for k, v in patch.items():
            setattr(D, k, v)
        rows[case][name] = pick(case, date) != base
        for k, v in orig.items():
            setattr(D, k, v)
    records = D.records(f"{V}/../use-cases/files/{case}/arxiv_records.xml")
    chosen = [r for r in records if r["id"] in ids]
    people = D.watchlist(f"{V}/../use-cases/files/{case}/watchlist.csv")
    # a cross-listed category counted as if primary
    extra = [r for r in records if D.on_date(r, date) and r["id"] not in ids and any(any(D.in_areas(c, areas) for c in r["categories"]) and any(D.name_matches(a, n) for a in r["authors"]) for n, areas in people)]
    rows[case]["counts cross-listed categories"] = bool(extra)
    rows[case]["lists co-authored paper twice"] = any(sum(D.in_areas(r["primary"], areas) and any(D.name_matches(a, n) for a in r["authors"]) for n, areas in people) > 1 for r in chosen)
    rows[case]["saves latest version PDF"] = any(r["version"] > 1 for r in chosen)
    rows[case]["only ids of the date's month"] = any(r["id"][:4] != date[2:4] + date[5:7] for r in chosen)
    rows[case]["latest (not v1) listing date / ID month"] = rows[case]["only ids of the date's month"]
names = list(next(iter(rows.values())))
print(f"{'mistake':40} " + " ".join(rows))
for n in names:
    if n == "latest (not v1) listing date / ID month":
        continue
    print(f"{n:40} " + " ".join("  X" if rows[c][n] else "  ." for c in rows))
