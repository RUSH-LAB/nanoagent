"""What every invoice-reconciliation verifier checks: the final reply's last <answer> block holds one
"<invoice> <balance>" line per invoice of invoices.csv, in its order, as SKILL.md states. The balances are the
student's arithmetic (submissions/invoice-reconciliation/verifier/rules.py), run on the case's invoices and on the
payments that count (received)."""

import csv
import json
import re
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"

# The payment exports of the cases that have others than payments.csv, and the file that corrects one.
EXPORTS = {
    "007": ["payments_q1_2026.csv", "payments_q2_2026.csv"],
    "008": ["payments_jul15_to_sep15.csv", "payments_sep01_to_oct31.csv"],
    "009": ["payments_original.csv"],
}
CORRECTIONS = {"009": "payments_corrections.csv"}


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
    """The amount, in dollars, as whole cents; a fraction of a cent is an error, never rounded or cut off."""
    value = Fraction(text) * 100
    if value.denominator != 1:
        raise ValueError(f"{text!r} is not a whole number of cents")
    return int(value)


def read(case, name):
    with open(FILES / case / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def by_reference(rows):
    """Each reference's payment, however many times its row comes; two different rows under one reference are an error."""
    payments = {}
    for row in rows:
        if payments.setdefault(row["Reference"], row) != row:
            raise ValueError(f"payment {row['Reference']!r} has two different rows")
    return payments


def received(case):
    """The case's payment rows that count: every row of its exports, or, when they have references, each reference's
    payment once, as its correction gives it if there is one."""
    rows = [row for name in EXPORTS.get(case, ["payments.csv"]) for row in read(case, name)]
    if not any("Reference" in row for row in rows):
        return rows
    payments = by_reference(rows)
    corrections = by_reference(read(case, CORRECTIONS[case])) if case in CORRECTIONS else {}
    if unknown := corrections.keys() - payments.keys():
        raise ValueError(f"case {case}: corrections of payments that are in no export: {sorted(unknown)}")
    return list((payments | corrections).values())


def answer(case):
    """EXPECTED: one "<invoice> <balance in dollars and cents>" line per invoice, in invoices.csv's order."""
    invoices = [SimpleNamespace(invoice_id=row["Invoice"], charge_cents=cents(row["Amount"]))
                for row in read(case, "invoices.csv")]
    listed = {invoice.invoice_id for invoice in invoices}
    payments = [SimpleNamespace(invoice_id=row["Invoice"], amount_cents=cents(row["Amount"]))
                for row in received(case) if row["Invoice"] in listed]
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
