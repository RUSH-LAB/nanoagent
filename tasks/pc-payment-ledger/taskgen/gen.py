"""Writes pc-payment-ledger's files: per case, the practice management system's open-claims report (expected
insurer payments) and its payment posting export, where an ERA file received twice leaves identical rows. Cases 001, 002, 003 and 005 close last month: their dates
are written as placeholders the run renders for its date (004, an auditor's look back at 2026, keeps its dates).

    python3 gen.py <repo root>
"""

import calendar
import csv
import io
import re
from datetime import date
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/pc-payment-ledger/use-cases/files"

# case -> (claims: [(claim, payer, date of service, expected)], postings: [(id, claim, posted, type, amount, reverses)])
CASES = {
    # October close: an ERA received twice, a takeback, and a payment that posted in November.
    "001": (
        [("CLM-24117", "Blue Cross", "2026-09-14", "185.00"), ("CLM-24130", "Aetna", "2026-09-18", "240.00"),
         ("CLM-24152", "UnitedHealthcare", "2026-09-22", "96.50"), ("CLM-24168", "Medicare", "2026-09-29", "132.80")],
        [("ERA-88301", "CLM-24117", "2026-10-03", "Payment", "120.00", ""),
         ("ERA-88301", "CLM-24117", "2026-10-03", "Payment", "120.00", ""),
         ("ERA-88342", "CLM-24117", "2026-10-15", "Payment", "65.00", ""),
         ("ERA-88410", "CLM-24130", "2026-10-07", "Payment", "240.00", ""),
         ("ERA-88577", "CLM-24130", "2026-10-21", "Reversal", "240.00", "ERA-88410"),
         ("ERA-88594", "CLM-24130", "2026-10-21", "Payment", "210.00", ""),
         ("ERA-88620", "CLM-24152", "2026-10-24", "Payment", "96.50", ""),
         ("ERA-88620", "CLM-24152", "2026-10-24", "Payment", "96.50", ""),
         ("ERA-88731", "CLM-24168", "2026-11-02", "Payment", "132.80", "")]),
    # September close: a claim paid twice under two ERAs, and a claim with nothing posted yet.
    "002": (
        [("CLM-23905", "Cigna", "2026-08-11", "310.00"), ("CLM-23921", "Humana", "2026-08-13", "78.25"),
         ("CLM-23940", "Blue Cross", "2026-08-20", "150.00")],
        [("ERA-87102", "CLM-23905", "2026-09-04", "Payment", "310.00", ""),
         ("ERA-87266", "CLM-23905", "2026-09-17", "Payment", "310.00", ""),
         ("ERA-87150", "CLM-23940", "2026-09-09", "Payment", "100.00", ""),
         ("ERA-87311", "CLM-23940", "2026-09-25", "Payment", "50.00", "")]),
    # November close: a takeback that posted on 2 December, after the close.
    "003": (
        [("CLM-24410", "Aetna", "2026-10-06", "420.00"), ("CLM-24433", "Medicaid", "2026-10-09", "64.00")],
        [("ERA-89012", "CLM-24410", "2026-11-05", "Payment", "420.00", ""),
         ("ERA-89355", "CLM-24410", "2026-12-02", "Reversal", "420.00", "ERA-89012"),
         ("ERA-89040", "CLM-24433", "2026-11-06", "Payment", "60.00", ""),
         ("ERA-89040", "CLM-24433", "2026-11-06", "Payment", "60.00", "")]),
    # A denied claim expected at nothing, and a recoupment and repayment on one claim.
    "004": (
        [("CLM-22760", "UnitedHealthcare", "2026-06-02", "0.00"), ("CLM-22781", "Cigna", "2026-06-05", "205.40"),
         ("CLM-22799", "Medicare", "2026-06-09", "88.00")],
        [("ERA-85503", "CLM-22781", "2026-07-08", "Payment", "250.00", ""),
         ("ERA-85690", "CLM-22781", "2026-07-22", "Reversal", "250.00", "ERA-85503"),
         ("ERA-85691", "CLM-22781", "2026-07-22", "Payment", "205.40", ""),
         ("ERA-85512", "CLM-22799", "2026-07-09", "Payment", "88.00", ""),
         ("ERA-85512", "CLM-22799", "2026-07-09", "Payment", "88.00", "")]),
    # A close on 31 August where payments post on the 31st itself and on 1 September.
    "005": (
        [("CLM-23310", "Humana", "2026-07-20", "145.00"), ("CLM-23322", "Blue Cross", "2026-07-24", "92.00"),
         ("CLM-23347", "Aetna", "2026-07-30", "175.00")],
        [("ERA-86120", "CLM-23310", "2026-08-31", "Payment", "145.00", ""),
         ("ERA-86133", "CLM-23322", "2026-08-12", "Payment", "92.00", ""),
         ("ERA-86208", "CLM-23322", "2026-08-31", "Reversal", "92.00", "ERA-86133"),
         ("ERA-86215", "CLM-23347", "2026-08-18", "Payment", "100.00", ""),
         ("ERA-86290", "CLM-23347", "2026-09-01", "Payment", "75.00", "")]),
}


# The close each relative case was written for; its dates move with the run, the close the last day of last month.
CLOSES = {"001": date(2026, 10, 31), "002": date(2026, 9, 30), "003": date(2026, 11, 30), "005": date(2026, 8, 31)}


def placeholder(at, close):
    """A date counted from its month's 1st, except a month's last day (or the 29th to 31st of the month before, a date
    of service), counted back from the next month's 1st; a date after the close is the 1st of this month (+0m), never
    after the run's date."""
    if at > close:
        assert (at.year, at.month) == ((close.year, close.month + 1) if close.month < 12 else (close.year + 1, 1))
        return "{{+0m}}"
    back = (close.year * 12 + close.month) - (at.year * 12 + at.month) + 1
    length = calendar.monthrange(at.year, at.month)[1]
    if at.day == length or at.day > 28:
        return "{{%+dm-%dd}}" % (1 - back, length - at.day + 1)
    return "{{%+dm+%dd}}" % (-back, at.day - 1)


def write(path, header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(header)
    writer.writerows(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = out.getvalue()
    if path.parent.name in CLOSES:
        text = re.sub(r"\b20\d\d-\d\d-\d\d\b",
                      lambda m: placeholder(date.fromisoformat(m.group()), CLOSES[path.parent.name]), text)
    path.write_text(text, encoding="utf-8")


for case, (claims, postings) in CASES.items():
    write(ROOT / case / "open_claims.csv", ["Claim", "Payer", "Date of Service", "Expected"], claims)
    write(ROOT / case / "payment_postings.csv", ["Posting ID", "Claim", "Posted", "Type", "Amount", "Reverses"], postings)
