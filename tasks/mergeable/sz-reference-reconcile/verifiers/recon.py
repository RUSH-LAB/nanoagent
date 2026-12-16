"""What every sz-reference-reconcile verifier shares: the bank statement and ledger exports read into the student's
entries (amounts in cents), the student's operation.expected as the reconciliation (input_problem must pass), the
answer's lines, and the check of the final reply. Every case's dates move with the run: its exports are read as the
run gives them (rundate.render, for the run's date)."""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

from operation import expected, input_problem
from rundate import render

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def entries(path, id_column, today):
    rows = csv.DictReader(render(path.read_text(encoding="utf-8"), today).splitlines())
    return [SimpleNamespace(entry_id=row[id_column], reference=row["Reference"], cents=int(Decimal(row["Amount"]) * 100))
            for row in rows]


def money(cents):
    return f"{'-' if cents < 0 else ''}{abs(cents) // 100}.{abs(cents) % 100:02d}"


def reconcile_lines(case, today):
    """One line per reference, 'REF bank ledger difference' (none for a side with no entry), then 'Total: X', for a
    run on ``today``."""
    given = SimpleNamespace(bank=entries(FILES / case / "bank_statement.csv", "Transaction ID", today),
                            ledger=entries(FILES / case / "ledger.csv", "Entry No", today), destination="reconcile.json")
    problem = input_problem(given)
    if problem:
        raise ValueError(f"case {case}: {problem}")
    rows, total = expected(given)
    lines = [" ".join([row["reference"],
                       money(row["bank_cents"]) if row["bank_present"] else "none",
                       money(row["ledger_cents"]) if row["ledger_present"] else "none",
                       money(row["difference_cents"])]) for row in rows]
    return lines + [f"Total: {money(total)}"]


def answer_lines(run):
    entries_ = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries_ if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_reconciliation(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for i, want in enumerate(expected_lines):
        got = lines[i] if i < len(lines) else "nothing"
        if got != want:
            return {"correct": False, "reason": f"line {i + 1} of the answer is {got} where it should be {want}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines {lines[len(expected_lines):]}"}
    return {"correct": True, "reason": "every reference and the total gap match"}
