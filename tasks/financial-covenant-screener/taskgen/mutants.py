"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/financial-covenant-screener/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from decimal import Decimal
from unittest import mock

sys.path.insert(0, ".")
import covenants  # noqa: E402, F401
import screen  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in CASES}
ORIGINAL = screen.company_screen


def run(n):
    return importlib.reload(importlib.import_module(f"verifier_{n}")).EXPECTED


def strict(maximum_shift, minimum_shift):
    tiny = Decimal("1e-12")
    return lambda rows, c, y, mx, mn: ORIGINAL(rows, c, y, mx - maximum_shift * tiny, mn + minimum_shift * tiny)


def any_year(rows, company, year, metric):
    for wanted in (year, None):
        for row in rows:
            if row["company"] == company and row["metric"] == metric and wanted in (None, row["fiscal_year"]):
                return row
    return None


def rounded_compare(rows, company, year, maximum, minimum):
    found = ORIGINAL(rows, company, year, maximum, minimum)
    for ratio, status, limit, passes in (("leverage_ratio", "leverage_status", maximum, lambda r, m: r <= m),
                                         ("interest_coverage_ratio", "coverage_status", minimum, lambda r, m: r >= m)):
        if getattr(found, ratio):
            setattr(found, status, screen.CovenantStatus.PASS if passes(Decimal(getattr(found, ratio)), limit)
                    else screen.CovenantStatus.FAIL)
    statuses = (found.leverage_status, found.coverage_status)
    found.classification = (screen.Classification.FAIL if screen.CovenantStatus.FAIL in statuses
                            else screen.Classification.INSUFFICIENT_DATA if screen.CovenantStatus.UNEVALUABLE in statuses
                            else screen.Classification.PASS)
    return found


def insufficient_first(rows, company, year, maximum, minimum):
    found = ORIGINAL(rows, company, year, maximum, minimum)
    if screen.CovenantStatus.UNEVALUABLE in (found.leverage_status, found.coverage_status):
        found.classification = screen.Classification.INSUFFICIENT_DATA
    return found


def negative_ebit_unevaluable(rows, company, year, maximum, minimum):
    ebit = screen.find(rows, company, year, "EBIT")
    if ebit is not None and screen.value(ebit) <= 0:
        rows = [row for row in rows if row is not ebit]
    return ORIGINAL(rows, company, year, maximum, minimum)


MUTANTS = {
    "leverage must be under the maximum": dict(target="covenants.company_screen", new=strict(1, 0)),
    "coverage must be over the minimum": dict(target="covenants.company_screen", new=strict(0, 1)),
    "rounded ratios compared": dict(target="covenants.company_screen", new=rounded_compare),
    "another year's figure filled in": dict(target="screen.find", new=any_year),
    "units ignored": dict(target="screen.SCALES", new={"thousand": "1", "million": "1"}),
    "units both read as millions": dict(target="screen.SCALES", new={"thousand": "1000000", "million": "1000000"}),
    "displays rounded half-even": dict(target="screen.display", new=lambda r: f"{r:.2f}"),
    "displays rounded as floats": dict(target="screen.display", new=lambda r: f"{round(float(r), 2):.2f}"),
    "missing data outranks a failure": dict(target="covenants.company_screen", new=insufficient_first),
    "negative EBIT unevaluable": dict(target="covenants.company_screen", new=negative_ebit_unevaluable),
}
failed = False
for name, patch in MUTANTS.items():
    with mock.patch(patch["target"], new=patch["new"]):
        wrong = [n for n in CASES if run(n) != RIGHT[n]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
