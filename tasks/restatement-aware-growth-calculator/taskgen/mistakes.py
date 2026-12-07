"""Checks that no restatement-aware-growth-calculator case is degenerate: each plausible mistake changes at least one
case's answer. Run from the task's verifiers/."""

import importlib
import inspect
import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal

sys.path.insert(0, ".")
import growth  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
ARGS = {case: eval(f"({re.search(r'expected[(](.*)[)]', inspect.getsource(m)).group(1)})")  # noqa: S307
        for case, m in MODULES.items()}


def numbers(lines):
    """The answer with revenues as numbers, as the checker compares them."""
    out = []
    for line in lines:
        if line.startswith(("Earlier: ", "Later: ")):
            label, source, value = line.split(" ")
            line = f"{label} {source} {Decimal(value).normalize()}"
        out.append(line)
    return out


def mistake(name, **patches):
    saved = {key: getattr(growth, key) for key in patches}
    for key, value in patches.items():
        setattr(growth, key, value)
    try:
        changed = [case for case in CASES if numbers(growth.expected(*ARGS[case])) != numbers(MODULES[case].EXPECTED)]
    finally:
        for key, value in saved.items():
            setattr(growth, key, value)
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


right_select, right_growth, right_normalized = growth.select, growth.growth, growth.normalized


def no_cutoff(records, company, year, as_of):
    return right_select(records, company, year, "9999-12-31")


def originals_only(records, company, year, as_of):
    return right_select([r for r in records if r["filing_kind"] == "original"], company, year, as_of)


def half_even(records, company, earlier_year, later_year, as_of):
    result = right_growth(records, company, earlier_year, later_year, as_of)
    if result[0] != "calculated":
        return result
    first, second = Decimal(result[3]), Decimal(result[4])
    change = ((second - first) / first * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return (*result[:6], format(change, ".2f"))


def zero_base_as_missing(records, company, earlier_year, later_year, as_of):
    result = right_growth(records, company, earlier_year, later_year, as_of)
    return ("missing_evidence", "", "", "", "", "", "") if result[0] == "undefined_base" else result


results = [
    mistake("filings after the cutoff used", select=no_cutoff),
    mistake("restatements ignored", select=originals_only),
    mistake("the scale ignored", normalized=lambda item: Decimal(item["value"])),
    mistake("thousand read as million", normalized=lambda item: Decimal(item["value"]) * 1000000),
    mistake("half-even rounding", growth=half_even),
    mistake("a zero base reported as missing evidence", growth=zero_base_as_missing),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
