"""Writes tasks/tonylexfi-vintage-guard: python3 gen.py <repo>. Each case is a release log export (release_log.csv)
and a cutoff and series list said in the message. Cases 001 and 002 use the student's ledger (fixtures/standard.json);
003 to 005 are new ledgers. The verifier recomputes the answer with vintage.py; this script checks it against the
student's expected() and that each plausible mistake changes some case's answer."""

import csv
import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/tonylexfi-vintage-guard"
OUT = REPO / "tasks/tonylexfi-vintage-guard"
HERE = Path(__file__).resolve().parent
# The student's standard ledger (fixtures/standard.json) with real-looking figures and release times: payroll changes
# in thousands out on the first Friday, permits (thousands, annual rate) and CPI (index x 10) mid-month.
STANDARD = [
    ["R1", "permits", "2026-08", 1412, "2026-09-17T12:30:00Z", 0],
    ["R2", "permits", "2026-08", 1406, "2026-10-16T12:30:00Z", 1],
    ["R3", "permits", "2026-09", 1388, "2026-10-16T12:30:00Z", 0],
    ["R4", "jobs", "2026-08", 142, "2026-09-04T12:30:00Z", 0],
    ["R5", "jobs", "2026-08", 136, "2026-10-02T12:30:00Z", 1],
    ["R6", "jobs", "2026-09", 0, "2026-10-02T12:30:00Z", 0],
    ["R8", "prices", "2026-08", 3241, "2026-09-11T12:30:00Z", 0],
    ["R9", "jobs", "2026-08", 131, "2026-10-02T12:30:00Z", 2],
]

CASES = {
    "001": {
        "cutoff": "2026-10-02T12:30:00Z", "series": ["jobs", "permits"], "rows": STANDARD,
        "prompt": "I'm backtesting our nowcast and need jobs and permits exactly as they stood at 12:30 UTC on October "
                  "2, 2026, the moment the September jobs report came out. Attached is the release log our data team "
                  "keeps, every release and revision. Which value was current for each month at that point?",
    },
    "002": {
        "cutoff": "2026-09-25T00:00:00Z", "series": ["jobs", "permits"], "rows": STANDARD,
        "prompt": "Same release log as last week (attached again). This time I need the jobs and permits vintage as "
                  "of midnight UTC at the start of September 25, 2026. What was current for each month?",
    },
    "003": {
        "cutoff": "2026-03-03T14:00:00Z", "series": ["cpi", "retail_sales"],
        "rows": [
            ["C-101", "cpi", "2026-01", 3105, "2026-02-12T13:30:00Z", 0],
            ["C-102", "cpi", "2026-01", 3112, "2026-02-25T13:30:00Z", 1],
            ["C-103", "cpi", "2026-01", 3109, "2026-02-20T13:30:00Z", 2],
            ["C-104", "cpi", "2026-02", 3120, "2026-03-03T14:00:00Z", 0],
            ["C-105", "cpi", "2026-02", 3125, "2026-03-03T14:00:01Z", 1],
            ["S-201", "retail_sales", "2026-01", 7040, "2026-02-14T15:00:00Z", 0],
            ["S-202", "retail_sales", "2026-02", 7011, "2026-03-04T15:00:00Z", 0],
            ["S-203", "retail_sales", "2026-01", 7052, "2026-03-03T13:59:59Z", 1],
            ["H-301", "housing_starts", "2026-01", 1402, "2026-02-18T13:30:00Z", 0],
        ],
        "prompt": "For a forecast evaluation I need CPI and retail sales as they stood at 2pm UTC on March 3, 2026, the "
                  "moment our model was run. The release log export from our database is attached. What was the "
                  "current reading for each month?",
    },
    "004": {
        "cutoff": "2026-06-30T23:59:59Z", "series": ["exports", "imports", "inventory_change"],
        "rows": [
            ["TR-1", "exports", "2026-05", 2510, "2026-06-04T12:30:00Z", 0],
            ["TR-2", "imports", "2026-05", 2733, "2026-06-04T12:30:00Z", 0],
            ["TR-3", "inventory_change", "2026-05", 0, "2026-06-04T12:30:00Z", 0],
            ["TR-9", "imports", "2026-05", 2739, "2026-06-18T12:30:00Z", 1],
            ["TR-12", "imports", "2026-05", 2741, "2026-06-18T12:30:00Z", 1],
            ["TR-15", "exports", "2026-05", 2498, "2026-06-30T12:30:00Z", 1],
            ["TR-16", "inventory_change", "2026-06", -12, "2026-07-02T12:30:00Z", 0],
        ],
        "prompt": "Can you pull the trade vintage as of the end of June 30, 2026, 23:59:59 UTC? I need exports, imports "
                  "and the inventory change series. Our release log is attached.",
    },
    "005": {
        "cutoff": "2026-11-06T13:30:00Z", "series": ["claims", "payrolls"],
        "rows": [
            ["P-1", "payrolls", "2026-08", 128, "2026-09-04T12:30:00Z", 0],
            ["P-2", "payrolls", "2026-09", 142, "2026-10-02T12:30:00Z", 0],
            ["P-3", "payrolls", "2026-08", 133, "2026-10-02T12:30:00Z", 1],
            ["Q-1", "claims", "2026-10", 221, "2026-11-05T13:30:00Z", 0],
            ["P-4", "payrolls", "2026-10", 0, "2026-11-06T13:30:00Z", 0],
            ["P-5", "payrolls", "2026-09", 151, "2026-11-06T13:30:00Z", 1],
            ["P-6", "payrolls", "2026-08", 131, "2026-11-06T13:30:00Z", 2],
            ["Q-2", "claims", "2026-10", 225, "2026-11-06T14:00:00Z", 1],
        ],
        "prompt": "We want to score our payrolls call against what was known the instant the jobs report came out, "
                  "8:30am New York time on Friday, November 6, 2026. I need payrolls and claims. The release log is "
                  "attached. Which reading was current for each month?",
    },
}

VERIFIER = '''"""Verifier for tonylexfi-vintage-guard case {n}: the releases current at {cutoff} for {series} (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "{cutoff}"
SERIES = {series!r}
EXPECTED = answer("{n}", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "vintage.py", OUT / "verifiers/vintage.py")
sys.path[:0] = [str(OUT / "verifiers"), str(STUDENT)]
import vintage  # noqa: E402
from verifier.rules import expected as student  # noqa: E402

for n, spec in CASES.items():
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    with open(folder / "release_log.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["release_id", "series", "period", "value", "published_utc", "revision"])
        writer.writerows(spec["rows"])
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py",
            "files": {"release_log.csv": f"use-cases/files/{n}/release_log.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, **spec), encoding="utf-8")
    got = vintage.answer(n, spec["cutoff"], spec["series"])
    data = SimpleNamespace(as_of=spec["cutoff"], wanted_series=spec["series"], releases=[
        SimpleNamespace(id=i, series=s, period=p, value=v, published_at=t, revision=r) for i, s, p, v, t, r in spec["rows"]])
    want = [f"{r['series']} {r['period']} {r['observation_id']} {r['value']}" for r in student(data)["rows"]] or ["none"]
    assert got == want, (n, got, want)
    print(n, got)


def wrong(spec, *, strict=False, by_revision=False, numeric_id=False, all_series=False, utc_clock=False):
    """The answer under one plausible mistake."""
    cutoff = spec["cutoff"]
    if utc_clock and spec["cutoff"] == "2026-11-06T13:30:00Z":
        cutoff = "2026-11-06T08:30:00Z"  # 8:30 New York time read as 8:30 UTC
    groups = {}
    for i, s, p, v, t, r in spec["rows"]:
        if (not all_series and s not in spec["series"]) or (t >= cutoff if strict else t > cutoff):
            continue
        rank = (r, t) if by_revision else (t, r, int(i.lstrip("RCSHTPQ-")) if numeric_id else i)
        if (s, p) not in groups or rank > groups[(s, p)][0]:
            groups[(s, p)] = (rank, i, v)
    return [f"{s} {p} {i} {v}" for (s, p), (_, i, v) in sorted(groups.items())] or ["none"]


for mistake in ["strict", "by_revision", "numeric_id", "all_series", "utc_clock"]:
    changed = [n for n, spec in CASES.items()
               if wrong(spec, **{mistake: True}) != vintage.answer(n, spec["cutoff"], spec["series"])]
    print(f"{mistake}: changes cases {changed}")
    assert changed, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
