"""A case's bill, told in its prompt, as the student's solver (rules.split) takes it, and the answer lines it gives."""

import json
import re
from pathlib import Path

from contract import Coupon, CouponKind, Kind, Line, ReceiptOutput
from rules import cents_text, split


def line(item, price, qty, kind, shared_by):
    return Line(item, price, str(qty), Kind(kind), list(shared_by))


def coupon(kind, value, items):
    return Coupon(CouponKind(kind), value, list(items))


def receipt(people, lines, food_tax, alcohol_tax, tip, coupons=(), treat=()):
    return ReceiptOutput("", list(people), list(lines), food_tax, alcohol_tax, tip, list(coupons), list(treat))


def expected(bill):
    """One "Name: $12.34" line per person in A to Z order, then "Total: $12.34"."""
    total, cents = split(bill)
    return [f"{name}: ${cents_text(cents[name])}" for name in sorted(bill.people)] + [f"Total: ${cents_text(total)}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"line {index + 1} is {got!r}, expected {want!r}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {lines[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every share and the total are right"}
