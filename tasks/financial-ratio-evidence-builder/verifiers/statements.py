"""A company's financial statements, exported to CSV, read into the student's facts and decided by ratio.expected.

The file holds one statement after another: a title, a line giving the unit, such as "(In thousands of U.S.
dollars)", a header row whose cells end with each column's fiscal year, then one row per line item. Amounts may
have thousands separators, and a loss or a negative amount is in parentheses. The student's find() reads the
module-level fixtures.RECORDS, so the facts read here take its place.
"""

import csv
import json
import re
from pathlib import Path

import fixtures
from contract import CalculateRatioInput, Ratio, RatioStatus
from ratio import expected

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
METRICS = {
    "Total current assets": ("Current assets", "year-end instant"),
    "Total current liabilities": ("Current liabilities", "year-end instant"),
    "Total assets": ("Total assets", "year-end instant"),
    "Net income": ("Net income", "full fiscal year"),
    "Net income (loss)": ("Net income", "full fiscal year"),
    "Net loss": ("Net income", "full fiscal year"),
}
CURRENCIES = {"U.S. dollars": "USD", "SEK": "SEK", "euros": "EUR"}
NAMES = {Ratio.CURRENT_RATIO: "Current ratio", Ratio.RETURN_ON_ASSETS: "Return on assets"}


def amount(cell: str) -> str:
    text = cell.replace(",", "").strip()
    return f"-{text[1:-1]}" if text.startswith("(") and text.endswith(")") else text


def facts(company: str, text: str) -> list[dict]:
    """Every fact the student's find() looks up, one per line item and column."""
    made, scale, currency, years = [], None, None, None
    for row in csv.reader(text.splitlines()):
        if not any(cell.strip() for cell in row):
            continue
        unit = re.fullmatch(r"\((?:In|Amounts in) (thousands|millions?) of (.+)\)|\(Amounts in (\w+) (thousands|millions?)\)", row[0])
        if unit:
            word = unit.group(1) or unit.group(4)
            scale = "thousand" if word.startswith("thousand") else "million"
            currency = CURRENCIES[unit.group(2) or unit.group(3)]
            continue
        if not row[0] and len(row) > 1:
            years = [re.findall(r"\d{4}", cell)[-1] for cell in row[1:]]
            continue
        if row[0] in METRICS:
            metric, basis = METRICS[row[0]]
            for year, cell in zip(years, row[1:]):
                if cell.strip():
                    source = f"{metric}-{year}"
                    assert all(item["source_id"] != source for item in made), source
                    made.append(fixtures.fact(source, company, f"FY{year}", metric, basis, amount(cell), currency, scale))
    return made


def lines(case: str, name: str, company: str, asked: list[tuple[str, str]]) -> list[str]:
    """One answer line per (ratio, fiscal year) asked, in order."""
    fixtures.RECORDS = tuple(facts(company, (CASES / case / name).read_text(encoding="utf-8")))
    made = []
    for ratio, year in asked:
        status, _, value = expected(CalculateRatioInput(company, f"FY{year}", Ratio(ratio)))
        label = f"{NAMES[Ratio(ratio)]} FY{year}"
        if status is RatioStatus.CALCULATED:
            made.append(f"{label}: {value}{'%' if Ratio(ratio) is Ratio.RETURN_ON_ASSETS else ''}")
        else:
            made.append(f"{label}: {'missing data' if status is RatioStatus.MISSING_COMPONENTS else 'undefined'}")
    return made


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_lines(run, expected_lines: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for mine, want in zip(got, expected_lines):
        if mine != want:
            return {"correct": False, "reason": f"the answer says {mine!r}, not {want!r}"}
    if len(got) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected_lines)}: {got}"}
    return {"correct": True, "reason": "every ratio is right"}
