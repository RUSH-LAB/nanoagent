"""The shared solver and check of financial-covenant-screener: the borrowers' figures, from the spreading tool's export
or as the message gives them, screened by the submission's code, one line per borrower and an overall line."""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path

from screen import Classification, company_screen

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
METRICS = {"Total Debt": "Debt", "EBITDA": "EBITDA", "EBIT": "EBIT", "Interest Expense": "Interest expense"}
UNITS = {"USD thousands": "thousand", "USD millions": "million"}
WORDS = {Classification.PASS: "pass", Classification.FAIL: "fail", Classification.INSUFFICIENT_DATA: "insufficient data"}


def fact(company, year, metric, value, scale):
    return {"source_id": f"{company} {year} {metric}", "company": company, "fiscal_year": year, "metric": metric,
            "value": value, "unit_scale": scale}


def from_export(case: str, export: str) -> list[dict]:
    with (FILES / case / export).open(encoding="utf-8", newline="") as handle:
        return [fact(row["Borrower"], row["Period"], METRICS[row["Line Item"]], row["Amount"], UNITS[row["Units"]])
                for row in csv.DictReader(handle)]


def from_message(told: list[tuple[str, str, str]]) -> list[dict]:
    return [fact(company, "FY2024", metric, value, "million") for company, metric, value in told]


def expected(rows: list[dict], year: str, maximum: str, minimum: str) -> list[str]:
    """Every borrower with figures for the year, in the order they first appear, then the overall result."""
    companies = list(dict.fromkeys(row["company"] for row in rows if row["fiscal_year"] == year))
    screens = [company_screen(rows, company, year, Decimal(maximum), Decimal(minimum)) for company in companies]
    classes = [screen.classification for screen in screens]
    overall = next((c for c in (Classification.FAIL, Classification.INSUFFICIENT_DATA) if c in classes), Classification.PASS)
    return [f"{s.company}: {WORDS[s.classification]}, leverage {s.leverage_ratio or 'n/a'}, "
            f"interest coverage {s.interest_coverage_ratio or 'n/a'}" for s in screens] + [f"Overall: {WORDS[overall]}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_screen(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line in got:
        if line not in expected:
            return {"correct": False, "reason": f"{line!r} is not one of {expected}"}
    missing = [line for line in expected if line not in got]
    if missing or len(got) != len(expected):
        return {"correct": False, "reason": f"the answer lacks {missing} or repeats a line"}
    return {"correct": True, "reason": "every borrower's ratios and result, and the overall result"}
