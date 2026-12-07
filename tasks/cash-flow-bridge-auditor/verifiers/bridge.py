"""A draft cash bridge audited with the student's audit.expected against the cash flow statement a case attaches.

The statement is an accounting export in thousands of US dollars: brackets for negatives, "-" for zero, a column per
year. Its six bridge lines are read for 2024 and turned into millions; they must be the student's records for the
company, which audit.expected compares the draft with.
"""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path

from audit import expected as audit
from contract import AuditCashBridgeInput, BridgeField
from fixtures import bridge

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
NAMES = {
    BridgeField.OPENING_CASH: "Opening cash",
    BridgeField.OPERATING: "Operating",
    BridgeField.INVESTING: "Investing",
    BridgeField.FINANCING: "Financing",
    BridgeField.FX_EFFECT: "FX effect",
    BridgeField.CLOSING_CASH: "Closing cash",
}
LINES = {
    BridgeField.OPENING_CASH: re.compile(r"Cash and cash equivalents at beginning of year"),
    BridgeField.OPERATING: re.compile(r"Net cash (from|used in) operating activities"),
    BridgeField.INVESTING: re.compile(r"Net cash (from|used in) investing activities"),
    BridgeField.FINANCING: re.compile(r"Net cash (from|used in) financing activities"),
    BridgeField.FX_EFFECT: re.compile(r"Effect of exchange rate changes on cash and cash equivalents"),
    BridgeField.CLOSING_CASH: re.compile(r"Cash and cash equivalents at end of year"),
}


def amount(cell: str) -> Decimal:
    """A statement cell in thousands: 1,200 or (1,200) or - for zero."""
    cell = cell.strip()
    if cell == "-":
        return Decimal(0)
    negative = cell.startswith("(") and cell.endswith(")")
    value = Decimal(cell.strip("()").replace(",", ""))
    return -value if negative else value


def statement(case: str, name: str) -> dict[BridgeField, str]:
    """The six bridge figures of the statement for 2024, in millions, written as the student's records write them."""
    rows = list(csv.reader((CASES / case / name).read_text(encoding="utf-8").splitlines()))
    header = next(row for row in rows if "2024" in row)
    column = header.index("2024")
    found = {}
    for field, line in LINES.items():
        (row,) = [row for row in rows if row and line.fullmatch(row[0])]
        found[field] = format((amount(row[column]) / 1000).normalize(), "f")
    return found


def expected(case: str, name: str, company: str, draft: dict[BridgeField, str]) -> list[str]:
    """The answer's lines for a draft (each figure as the person wrote it) against the statement ``name``."""
    figures = statement(case, name)
    records = {row["field"]: row["value"] for row in bridge(company, "FY2024")}
    assert figures == records, f"{name} does not state {company}'s records: {figures} != {records}"
    status, issues, closing, residual = audit(AuditCashBridgeInput(company, "FY2024", *(draft[field] for field in NAMES)))
    lines = [f"{NAMES[issue.field]}: draft {issue.proposed_value}, statement {issue.authoritative_value}" for issue in issues]
    return lines + [f"Corrected closing cash: {closing}", f"Residual: {residual}"]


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
