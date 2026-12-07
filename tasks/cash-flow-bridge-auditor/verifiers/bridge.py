"""A draft cash bridge audited with the student's audit.expected against the cash flow statement a case attaches.

The statement is an accounting export of a real filing, in thousands of US dollars: brackets for negatives, "-" or 0
for zero, a column per year. Each statement words its lines its own way, so a case names the line it reads for each
bridge figure; a statement with no exchange-rate line has an FX effect of 0. The figures, in millions, become the
student's records for the company, which audit.expected compares the draft with.
"""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path

import fixtures
from audit import expected as audit
from contract import AuditCashBridgeInput, BridgeField

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
NAMES = {
    BridgeField.OPENING_CASH: "Opening cash",
    BridgeField.OPERATING: "Operating",
    BridgeField.INVESTING: "Investing",
    BridgeField.FINANCING: "Financing",
    BridgeField.FX_EFFECT: "FX effect",
    BridgeField.CLOSING_CASH: "Closing cash",
}


def amount(cell: str) -> Decimal:
    """A statement cell in thousands: 1,200 or (1,200) or - for zero."""
    cell = cell.strip()
    if cell == "-":
        return Decimal(0)
    negative = cell.startswith("(") and cell.endswith(")")
    value = Decimal(cell.strip("()").replace(",", ""))
    return -value if negative else value


def statement(case: str, name: str, year: str, lines: dict[BridgeField, str | None]) -> dict[BridgeField, str]:
    """The six bridge figures of the statement for ``year``, in millions, written as the student's records write them.
    ``lines`` gives each figure's row label; None for the FX effect means the statement has no such line."""
    rows = list(csv.reader((CASES / case / name).read_text(encoding="utf-8").splitlines()))
    header = next(row for row in rows if year in row)
    column = header.index(year)
    found = {}
    for field in NAMES:
        if lines[field] is None:
            assert field is BridgeField.FX_EFFECT, field
            found[field] = "0"
            continue
        (row,) = [row for row in rows if row and row[0] == lines[field]]
        found[field] = format((amount(row[column]) / 1000).normalize(), "f")
    return found


def expected(case: str, name: str, company: str, year: str, lines: dict[BridgeField, str | None],
             draft: dict[BridgeField, str]) -> list[str]:
    """The answer's lines for a draft (each figure as the person wrote it) against the statement ``name``."""
    figures = statement(case, name, year, lines)
    fixtures.RECORDS = tuple(fixtures.record(f"{case}-{field.value}", company, f"FY{year}", field, value)
                             for field, value in figures.items())
    status, issues, closing, residual = audit(AuditCashBridgeInput(company, f"FY{year}", *(draft[field] for field in NAMES)))
    found = [f"{NAMES[issue.field]}: draft {issue.proposed_value}, statement {issue.authoritative_value}" for issue in issues]
    return found + [f"Corrected closing cash: {closing}", f"Residual: {residual}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_lines(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for mine, want in zip(got, expected):
        if mine != want:
            return {"correct": False, "reason": f"the answer says {mine!r}, not {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got}"}
    return {"correct": True, "reason": "the mismatches, corrected closing cash and residual are right"}
