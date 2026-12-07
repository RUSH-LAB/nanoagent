"""A case's sheet read from its CSV export, the requested cells' values by the student's recalc, written as answer
lines, and the check of the final reply's <answer> block."""

import csv
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

from recalc import Sheet

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")


def read_sheet(case, name):
    """Row n of the file is sheet row n, the first column A; an empty field is an empty cell."""
    with open(CASES / case / name, newline="", encoding="utf-8") as handle:
        return {f"{chr(ord('A') + col)}{row}": content
                for row, fields in enumerate(csv.reader(handle), start=1)
                for col, content in enumerate(fields) if content != ""}


def shown(value):
    """A value as the answer writes it: a number exactly if its decimal ends, else to 6 decimal places."""
    if value.kind == "number":
        fraction = Fraction(value.payload)
        denominator = fraction.denominator
        for prime in (2, 5):
            while denominator % prime == 0:
                denominator //= prime
        exact = Decimal(fraction.numerator) / Decimal(fraction.denominator)
        if denominator != 1:
            exact = exact.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
        text = format(exact, "f")
        return text.rstrip("0").rstrip(".") if "." in text else text
    if value.kind == "boolean":
        return "TRUE" if value.payload else "FALSE"
    return "" if value.kind == "empty" else value.payload


def expected(case, name, cells):
    """One `<cell>: <value>` line per requested cell, in the order asked."""
    sheet = Sheet(read_sheet(case, name))
    return [f"{cell}: {shown(sheet.value(cell))}" for cell in cells]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def same(got, want):
    """A number matches when it rounds to the expected one at the expected's decimal places; anything else exactly."""
    label, value = want.split(": ", 1)
    if not got.startswith(label + ": "):
        return False
    reported = got[len(label) + 2:]
    if NUMBER.fullmatch(value) and NUMBER.fullmatch(reported):
        places = Decimal(value).as_tuple().exponent
        return Decimal(reported).quantize(Decimal(1).scaleb(min(places, 0)), rounding=ROUND_HALF_UP) == Decimal(value)
    return reported == value


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got is None or not same(got, want):
            return {"correct": False, "reason": f"line {index + 1} is {got!r}, expected {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "every requested cell's value is right"}
