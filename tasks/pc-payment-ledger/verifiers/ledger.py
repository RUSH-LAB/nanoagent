"""The shared solver and check of pc-payment-ledger: the open-claims report and the payment posting export read
into the submission's LedgerInput (dollars to cents), reconciled at the close date by its reconcile_ledger."""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path

from contract import Claim, Event, EventKind, LedgerInput
from core import reconcile_ledger

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def rows(case: str, name: str) -> list[dict]:
    with (FILES / case / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def cents(text: str) -> int:
    return int(Decimal(text) * 100)


def dollars(value: int) -> str:
    return f"{'-' if value < 0 else ''}{abs(value) // 100}.{abs(value) % 100:02d}"


def expected(case: str, close: str) -> list[str]:
    claims = [Claim(row["Claim"], cents(row["Expected"])) for row in rows(case, "open_claims.csv")]
    events = [Event(row["Posting ID"], row["Claim"], row["Posted"], EventKind(row["Type"].lower()), cents(row["Amount"]),
                    row["Reverses"]) for row in rows(case, "payment_postings.csv")]
    found = reconcile_ledger(LedgerInput(close, claims, events), None)
    return [f"{b.claim_id}: {b.status.value}, balance {dollars(b.balance_cents)}" for b in found.balances]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_ledger(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every claim's status and balance, in the report's order"}
