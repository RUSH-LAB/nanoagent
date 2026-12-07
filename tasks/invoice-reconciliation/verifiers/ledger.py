"""What every invoice-reconciliation verifier checks: the final reply's last <answer> block holds one
"<invoice> <balance>" line per invoice of invoices.csv, in its order, as SKILL.md states. The balances are the
student's arithmetic (submissions/invoice-reconciliation/verifier/rules.py), run on the case's two exports."""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def arithmetic(invoices, payments):
    """The student's verifier/rules.py arithmetic, unchanged: each invoice's charge less its signed payments, in
    cents; None for data it refuses (a blank or repeated invoice, a negative charge, a payment to no invoice)."""
    totals = {}
    for invoice in invoices:
        if (not invoice.invoice_id or invoice.invoice_id in totals or invoice.charge_cents < 0):
            return None
        totals[invoice.invoice_id] = invoice.charge_cents
    for payment in payments:
        if payment.invoice_id not in totals:
            return None
        totals[payment.invoice_id] -= payment.amount_cents
    return totals


def cents(text):
    return int(Decimal(text) * 100)


def read(case, name):
    with open(FILES / case / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def answer(case):
    """EXPECTED: one "<invoice> <balance in dollars and cents>" line per invoice, in invoices.csv's order."""
    invoices = [SimpleNamespace(invoice_id=row["Invoice"], charge_cents=cents(row["Amount"]))
                for row in read(case, "invoices.csv")]
    payments = [SimpleNamespace(invoice_id=row["Invoice"], amount_cents=cents(row["Amount"]))
                for row in read(case, "payments.csv")]
    totals = arithmetic(invoices, payments)
    if totals is None:
        raise ValueError(f"case {case}: the student's arithmetic refuses its data")
    return [f"{key} {'-' if value < 0 else ''}{abs(value) // 100}.{abs(value) % 100:02d}" for key, value in totals.items()]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, case):
    """Whether the answer's lines are exactly every invoice's balance, in invoices.csv's order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(case)
    got = [" ".join(line.split()) for line in lines]
    extra = [line for line in got if line not in want]
    if extra:
        return {"correct": False, "reason": f"the answer has {extra[0]!r}, which is not a balance; the answer is {want!r}"}
    missing = [line for line in want if line not in got]
    if missing:
        return {"correct": False, "reason": f"the answer misses {missing[0]!r}; the answer is {want!r}"}
    if got != want:
        return {"correct": False, "reason": f"the lines are not each once in invoices.csv's order: {got!r}"}
    return {"correct": True, "reason": f"the answer is exactly {want!r}"}
