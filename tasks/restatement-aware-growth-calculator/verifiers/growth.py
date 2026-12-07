"""The student's growth calculation (verifier/growth.py: normalized and expected; verifier/fixtures.py: select), on
the filings read from the case's filings.csv, the answer lines written from it, and the check of the final reply's
<answer> block."""

import csv
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
SCALES = {"units": "1", "thousand": "1000", "million": "1000000"}


def read_filings(case):
    with open(CASES / case / "filings.csv", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def select(records, company, fiscal_year, as_of_date):
    candidates = [
        r
        for r in records
        if r["company"] == company and r["fiscal_year"] == fiscal_year and r["published_date"] <= as_of_date
    ]
    return max(candidates, key=lambda r: r["published_date"]) if candidates else None


def normalized(item):
    return Decimal(item["value"]) * Decimal(SCALES[item["unit_scale"]])


def growth(records, company, earlier_year, later_year, as_of_date):
    """(status, earlier source, later source, earlier value, later value, currency, growth percent)."""
    earlier = select(records, company, earlier_year, as_of_date)
    later = select(records, company, later_year, as_of_date)
    if earlier is None or later is None or earlier["currency"] != later["currency"]:
        return ("missing_evidence", "", "", "", "", "", "")
    first, second = normalized(earlier), normalized(later)
    common = (earlier["source_id"], later["source_id"], format(first, "f"), format(second, "f"), earlier["currency"])
    if first <= 0:
        return ("undefined_base", *common, "")
    change = ((second - first) / first * Decimal(100)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return ("calculated", *common, format(change, ".2f"))


def expected(case, company, earlier_year, later_year, as_of_date):
    status, first_id, second_id, first, second, currency, change = growth(
        read_filings(case), company, earlier_year, later_year, as_of_date)
    if status == "missing_evidence":
        return ["Status: missing_evidence"]
    lines = [f"Status: {status}", f"Earlier: {first_id} {first}", f"Later: {second_id} {second}",
             f"Currency: {currency}"]
    return lines + ([f"Growth: {change}%"] if change else [])


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def same(got, want):
    """Two answer lines agree; a revenue (Earlier, Later) may be written with any decimals that keep its value."""
    if got is None:
        return False
    if want.startswith(("Earlier: ", "Later: ")):
        label, source, value = want.split(" ")
        parts = got.split(" ")
        if len(parts) != 3 or parts[:2] != [label, source] or not re.fullmatch(r"-?\d+(\.\d+)?", parts[2]):
            return False
        return Decimal(parts[2]) == Decimal(value)
    return got == want


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if not same(got, want):
            return {"correct": False, "reason": f"line {index + 1} is {got!r}, expected {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "matches"}
