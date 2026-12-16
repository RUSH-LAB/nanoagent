"""The facts of a case whose numbers are in a spreadsheet the person attached: each row says that the counts in its
unknowns' columns, times the unknowns, add up to its total column."""

import csv
from fractions import Fraction
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases"


def facts(path, columns, total):
    """A and b from the CSV at CASES / path: one equation per row, the counts in ``columns``, the total in ``total``."""
    with (CASES / path).open(encoding="utf-8", newline="") as sheet:
        rows = list(csv.DictReader(sheet))
    return [[Fraction(row[column]) for column in columns] for row in rows], [Fraction(row[total]) for row in rows]
