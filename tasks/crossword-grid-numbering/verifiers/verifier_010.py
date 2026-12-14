"""Use case 010 of crossword-grid-numbering: an 11x11 laid out in a spreadsheet and exported as CSV, an x in a cell for a black square and an empty cell for a white one."""

import csv

from clues import CASES, check_answer, expected

with (CASES / "010" / "Crossword grid - Sheet1.csv").open(encoding="utf-8", newline="") as sheet:
    ROWS = ["".join("#" if cell.strip().lower() == "x" else "." for cell in row) for row in csv.reader(sheet) if row]
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
