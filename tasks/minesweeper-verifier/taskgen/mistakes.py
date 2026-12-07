"""Checks that no minesweeper-verifier case is degenerate: each plausible mistake in replaying changes at least one
case's answer. Run from tasks/minesweeper-verifier/verifiers."""

import importlib
import sys

sys.path.insert(0, ".")
import game  # noqa: E402, F401

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}


def neighbours(cell, diagonal=True):
    row, col = cell
    steps = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    if not diagonal:
        steps = [(-1, 0), (0, -1), (0, 1), (1, 0)]
    return {(row + dr, col + dc) for dr, dc in steps if 0 <= row + dr < 5 and 0 <= col + dc < 5}


def replay(mines, opening, order, flood="full", skip_open=True, opening_counts=False, stop_won=True, stop_lost=True,
           count_opening=True, transposed=False):
    """A replay with one rule changed; the answer lines."""
    def clue(cell):
        return len(neighbours(cell) & mines)

    def reveal(opened, cell):
        pending = [cell]
        while pending:
            current = pending.pop()
            if current in opened:
                continue
            opened.add(current)
            if clue(current) == 0 and flood != "none":
                more = neighbours(current, diagonal=flood != "sideways") - opened - mines
                pending.extend(more if flood != "one" or current == cell else [])

    opened = set()
    reveal(opened, opening)
    first = set(opened)
    reveals = [opening[0] * 5 + opening[1]] if opening_counts else []
    status = "lost"
    for index in order:
        cell = divmod(index, 5)[::-1] if transposed else divmod(index, 5)
        if cell in opened and skip_open:
            continue
        reveals.append(index)
        if cell in mines:
            status = "lost"
            if stop_lost:
                break
            continue
        reveal(opened, cell)
        if len(opened) == 25 - len(mines):
            status = "won"
            if stop_won:
                break
    safe = len(opened) - (0 if count_opening else len(first))
    return [f"Reveals: {', '.join(map(str, reveals))}", f"Result: {status}", f"Safe cells open: {safe}"]


def mistake(name, **change):
    changed = [case for case in CASES
               if replay(MODULES[case].MINES, MODULES[case].OPENING, MODULES[case].ORDER, **change) != MODULES[case].EXPECTED]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert all(replay(MODULES[c].MINES, MODULES[c].OPENING, MODULES[c].ORDER) == MODULES[c].EXPECTED for c in CASES)
results = [
    mistake("no flood from a 0", flood="none"),
    mistake("the flood stops after one step", flood="one"),
    mistake("the flood spreads only sideways", flood="sideways"),
    mistake("clicks on already open cells counted as reveals", skip_open=False),
    mistake("the first click counted as a reveal", opening_counts=True),
    mistake("play goes on after the board is cleared", stop_won=False),
    mistake("play goes on after a mine", stop_lost=False),
    mistake("the first click's cells left out of the count", count_opening=False),
    mistake("an index read as column times 5 plus row", transposed=True),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
