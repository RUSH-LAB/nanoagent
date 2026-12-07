"""Checks that no crossword case is degenerate: each plausible mistake, written as another numbering, changes at
least one case's answer. Run from tasks/crossword-grid-numbering/verifiers."""

import importlib
import sys

sys.path.insert(0, ".")
import clues  # noqa: E402
from grid import Direction, Entry  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}


def numbering(rows, minimum=2, shared=True, column_wise=False, singles_counted=False):
    n = len(rows)

    def white(r, c):
        return 0 <= r < n and 0 <= c < n and rows[r][c] == "."

    def run(r, c, dr, dc):
        length = 0
        while white(r + dr * length, c + dc * length):
            length += 1
        return length

    cells = [(c, r) for c in range(n) for r in range(n)] if column_wise else [(r, c) for r in range(n) for c in range(n)]
    entries, counter = [], 1
    for r, c in ((cells[i] if not column_wise else cells[i][::-1]) for i in range(len(cells))):
        if not white(r, c):
            continue
        across = run(r, c, 0, 1) if not white(r, c - 1) else 0
        down = run(r, c, 1, 0) if not white(r - 1, c) else 0
        starts = [(d, length) for d, length in ((Direction.ACROSS, across), (Direction.DOWN, down)) if length >= minimum]
        if not starts and not (singles_counted and (across or down)):
            continue
        for direction, length in starts:
            entries.append(Entry(counter, direction, r, c, length))
            if not shared:
                counter += 1
        if shared or not starts:
            counter += 1
    return sorted(entries, key=lambda e: e.number)


def mistake(name, **options):
    saved = clues.number
    clues.number = lambda rows: numbering(rows, **options)
    try:
        changed = [case for case in CASES if clues.expected(MODULES[case].ROWS) != MODULES[case].EXPECTED]
    finally:
        clues.number = saved
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert all(clues.expected(MODULES[case].ROWS) == MODULES[case].EXPECTED for case in CASES)
results = [
    mistake("two-letter entries left out", minimum=3),
    mistake("single white squares given numbers", minimum=1),
    mistake("a square starting both directions given two numbers", shared=False),
    mistake("squares read column by column", column_wise=True),
    mistake("a square starting only one-letter runs still takes a number", singles_counted=True),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
