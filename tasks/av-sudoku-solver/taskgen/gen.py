"""Writes av-sudoku-solver's five sudoku-app screenshots, use cases and verifiers from the student's puzzles
(src/plugin/puzzles.py), and checks each case: python gen.py <repo> (needs Pillow: the repo's .venv)."""

import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/av-sudoku-solver"
sys.path.insert(0, str(TASK / "verifiers"))
from sudoku import solve  # noqa: E402  (the student's verifier/sudoku.py, copied)

PUZZLES = {  # the student's src/plugin/puzzles.py
    "sudoku-01": ".79.6.5.8.6..917.2....5.......4.6.21.8.9.3....24.159.65....7683..75.219.418.39..7",
    "sudoku-02": "7..8..4...92..65..1.4735..92.5........95.38.738........37.....6..86.71..4.6..9...",
    "sudoku-03": "4.2.13.786.7.....3.3...72.........9..4.72.81.....64.5..7.59..3..8.............1..",
    "sudoku-04": "...8536.....4.......17...3..9..3..7..4..6...5.5.27.1..........8..6...3594.....7..",
    "sudoku-05": "5..8..4...92..65..1.4735..92.5........95.38.738........37.....6..86.71..4.6..9...",
}


def count_solutions(cells, limit=2):
    best = None
    for i in range(81):
        if cells[i] == ".":
            r, c = divmod(i, 9)
            used = set(cells[r * 9:r * 9 + 9]) | set(cells[c::9])
            br, bc = 3 * (r // 3), 3 * (c // 3)
            used |= {cells[(br + a) * 9 + bc + b] for a in range(3) for b in range(3)}
            opts = [d for d in "123456789" if d not in used]
            if best is None or len(opts) < len(best[1]):
                best = (i, opts)
    if best is None:
        return 1
    n = 0
    for d in best[1]:
        cells[best[0]] = d
        n += count_solutions(cells, limit - n)
        cells[best[0]] = "."
        if n >= limit:
            break
    return n


FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def screenshot(path, givens, entries, notes, level, clock):
    """A phone sudoku app: givens black, the player's entries blue, notes small and grey in their cell's corners."""
    W, H, M, top = 1080, 1700, 48, 330
    cell = (W - 2 * M) // 9
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((W // 2, 90), "Sudoku", fill=(30, 30, 30), font=ImageFont.truetype(BOLD, 56), anchor="mm")
    small = ImageFont.truetype(FONT, 40)
    d.text((M, 230), level, fill=(110, 110, 120), font=small, anchor="lm")
    d.text((W - M, 230), clock, fill=(110, 110, 120), font=small, anchor="rm")
    big, note = ImageFont.truetype(FONT, 74), ImageFont.truetype(FONT, 30)
    for i in range(81):
        r, c = divmod(i, 9)
        x, y = M + c * cell, top + r * cell
        if givens[i] != ".":
            d.text((x + cell / 2, y + cell / 2), givens[i], fill=(20, 20, 20), font=big, anchor="mm")
        elif i in entries:
            d.text((x + cell / 2, y + cell / 2), entries[i], fill=(40, 90, 220), font=big, anchor="mm")
        else:
            for digit in notes.get(i, ""):
                k = int(digit) - 1
                d.text((x + cell * (k % 3 * 2 + 1) / 6, y + cell * (k // 3 * 2 + 1) / 6), digit, fill=(130, 130, 140),
                       font=note, anchor="mm")
    for k in range(10):
        w = 6 if k % 3 == 0 else 2
        colour = (40, 40, 40) if k % 3 == 0 else (170, 170, 180)
        d.line([(M + k * cell, top), (M + k * cell, top + 9 * cell)], fill=colour, width=w)
        d.line([(M, top + k * cell), (M + 9 * cell, top + k * cell)], fill=colour, width=w)
    pad = ImageFont.truetype(FONT, 80)
    for k in range(9):
        d.text((M + cell * (k + 0.5), top + 9 * cell + 170), str(k + 1), fill=(40, 90, 220), font=pad, anchor="mm")
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


rng = random.Random(7)


def correct_entries(puzzle, n):
    truth = solve(list(puzzle))
    empty = [i for i in range(81) if puzzle[i] == "."]
    return {i: truth[i] for i in sorted(rng.sample(empty, n))}


def candidates(cells, i):
    r, c = divmod(i, 9)
    used = set(cells[r * 9:r * 9 + 9]) | set(cells[c::9])
    br, bc = 3 * (r // 3), 3 * (c // 3)
    used |= {cells[(br + a) * 9 + bc + b] for a in range(3) for b in range(3)}
    return "".join(x for x in "123456789" if x not in used)


# Case 3: the player's entries, one of them wrong but repeating nothing on the board, so the board as shown
# (entries taken as givens) has no solution while the puzzle (givens only) has one.
p3 = PUZZLES["sudoku-03"]
truth3 = solve(list(p3))
entries3 = correct_entries(p3, 9)
for i in [i for i in range(81) if p3[i] == "." and i not in entries3]:
    board = list(p3)
    for j, v in entries3.items():
        board[j] = v
    wrong = [x for x in candidates(board, i) if x != truth3[i]]
    if wrong:
        board[i] = wrong[0]
        if count_solutions(board) == 0:
            entries3[i] = wrong[0]
            break
# Case 4: the notes the app fills in (every candidate) in the empty cells of the first three rows.
p4 = PUZZLES["sudoku-04"]
notes4 = {i: candidates(list(p4), i) for i in range(27) if p4[i] == "."}

CASES = {
    "001": ("sudoku-01", {}, {}, "Easy", "04:12",
            "I've been staring at this one for ages and I'm stuck. Can you finish it for me?"),
    "002": ("sudoku-02", correct_entries(PUZZLES["sudoku-02"], 14), {}, "Medium", "11:47",
            "Halfway through this morning's sudoku and I've hit a wall. Screenshot attached, what's the full "
            "solution?"),
    "003": ("sudoku-03", entries3, {}, "Hard", "23:05",
            "ok this one is driving me mad. what's the answer?"),
    "004": ("sudoku-04", {}, notes4, "Expert", "08:31",
            "My app's expert level puzzle, I turned on auto notes for the top rows and still can't see a way in. "
            "Could you solve it?"),
    "005": ("sudoku-05", {}, {}, "Custom", "15:58",
            "There's a sudoku in today's paper and I typed it into my app so I could play it on my phone, but I "
            "can't get anywhere with it. What's the solution?"),
}

for n, (pid, entries, notes, level, clock, prompt) in CASES.items():
    puzzle = PUZZLES[pid]
    board = list(puzzle)
    for i, v in entries.items():
        board[i] = v
    solutions = count_solutions(list(puzzle))
    print(n, pid, "solutions of the givens:", solutions, "| of the board as shown:", count_solutions(board))
    assert solutions == (0 if pid == "sudoku-05" else 1)
    screenshot(TASK / f"use-cases/files/{n}/screenshot.png", puzzle, entries, notes, level, clock)
    rows = [puzzle[i:i + 9] for i in range(0, 81, 9)]
    shown = ", ".join(f"row {i // 9 + 1} column {i % 9 + 1}: {v}" for i, v in entries.items())
    note_text = "; ".join(f"row {i // 9 + 1} column {i % 9 + 1}: {v}" for i, v in notes.items())
    (TASK / f"verifiers/verifier_{n}.py").write_text(
        f'''"""Use case {n} of av-sudoku-solver: the screenshot of {pid}."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens (black), row by row, . for a cell without one.{
f"""
# Not givens, so not here: the player's own entries (blue), {shown}.""" if entries else ""}{
f"""
# Not givens, so not here: the app's notes (small, grey) in the top rows' empty cells, {note_text}.""" if notes else ""}
GIVENS = {json.dumps(rows, indent=4).replace(chr(10) + "]", "," + chr(10) + "]")}
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
''', encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {"screenshot.png": f"use-cases/files/{n}/screenshot.png"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
print("written")
