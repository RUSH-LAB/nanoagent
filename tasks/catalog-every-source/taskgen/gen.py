"""Writes catalog-every-source's five cases: each a catalog session (.catalog/session.bin, holding the student's mock
catalog for the skill's tools/catalog.py) and the team lead's request, the verifiers, and checks that every plausible
mistake changes some case: python3 gen.py <repo>"""

import json
import sys
import zlib
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/catalog-every-source"
ROWS = json.loads((TASK / "verifiers/catalog.json").read_text(encoding="utf-8"))["sources"]
sys.path.insert(0, str(TASK / "verifiers"))
import listing  # noqa: E402

# Each case: the filter the person asks for (domains, formats, access methods, licenses, updated since), the prompt.
CASES = {
    "001": ((["climate"], [], [], [], 0),
            "Can you go through our data catalog and list every current climate source, with how each one is accessed? "
            "I'm putting together the inventory for the climate team."),
    "002": ((["health", "finance"], ["csv", "parquet"], [], [], 2020),
            "I need all the health and finance datasets in the catalog that come as CSV or Parquet and were updated in "
            "2020 or later. Ids and access methods please, skip anything that's been replaced by a newer listing."),
    "003": (([], [], ["rest", "hub"], ["cc-by", "cc0"], 0),
            "We're only allowed to use openly licensed sources (CC BY or CC0) that we can pull over a REST API or from "
            "a hub. Which ones in the catalog qualify, across every domain?"),
    "004": ((["transport", "education"], [], ["sql"], [], 2022),
            "list the transport and education sources we read through sql that were updated 2022 or later"),
    "005": ((["energy"], ["xml"], [], ["proprietary"], 2015),
            "Before the license renewal I want to know which energy sources in the catalog are XML under a "
            "proprietary license and were updated since 2015. Can you check?"),
}

VERIFIER = '''"""Use case {n} of catalog-every-source: list every current source the person's filter matches."""

from listing import check_catalog, expected_lines, read_all, source_filter

# The filter the person asks for.
DOMAINS, FORMATS, ACCESS, LICENSES, SINCE = {filter!r}
EXPECTED = expected_lines(source_filter(DOMAINS, FORMATS, ACCESS, LICENSES, SINCE))


def right_workspace(workspace, expected):
    read_all(workspace, DOMAINS)


def check(run):
    return check_catalog(run, "{n}", EXPECTED, DOMAINS)
'''

for n, (wanted, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / n / ".catalog"
    folder.mkdir(parents=True, exist_ok=True)
    session = {"sources": ROWS, "now": 0, "used": 0, "issued": [], "calls": []}
    (folder / "session.bin").write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, filter=wanted), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {".catalog/session.bin": f"use-cases/files/{n}/.catalog/session.bin"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")


def misread(wanted, *, keep_outdated=False, strict_year=False, pages=None, ignore=None):
    domains, formats, access, licenses, since = wanted
    listed = [r for r in ROWS if not domains or r["domain"] in domains]
    if pages is not None:
        listed = listed[:pages * 5]
    out = []
    for r in listed:
        if r["superseded_by"] and not keep_outdated:
            continue
        if formats and r["format"] not in formats and ignore != "format":
            continue
        if access and r["access_method"] not in access and ignore != "access":
            continue
        if licenses and r["license"] not in licenses and ignore != "license":
            continue
        if (r["updated"] <= since if strict_year and since else r["updated"] < since):
            continue
        out.append(f"{r['id']} {r['access_method']}")
    return sorted(out) or [listing.NONE]


MISTAKES = {"outdated listings kept": {"keep_outdated": True}, "updated in the year named left out": {"strict_year": True},
            "the last page never read": {"pages": -1}, "only the first page read": {"pages": 1},
            "the license left out of the filter": {"ignore": "license"},
            "the access method left out": {"ignore": "access"}, "the format left out": {"ignore": "format"}}
bad = False
for n, (wanted, _) in CASES.items():
    expected = sorted(listing.expected_lines(listing.source_filter(*wanted)))
    assert expected == misread(wanted), (n, expected, misread(wanted))
    print(n, len([r for r in ROWS if not wanted[0] or r["domain"] in wanted[0]]), "listed", expected)


def pages_cut(wanted, kw):
    if kw.get("pages") == -1:
        listed = len([r for r in ROWS if not wanted[0] or r["domain"] in wanted[0]])
        return {"pages": max(0, (listed - 1) // 5)}
    return kw


for mistake, kw in MISTAKES.items():
    changed = [n for n, (w, _) in CASES.items() if misread(w, **pages_cut(w, kw)) != misread(w)]
    print(f"{mistake:40} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
