"""Builds tasks/puzzle-solver. Run from the worktree: python3 gen.py

Each case is a level file of a block-puzzle game whose pieces drop in as drawn: a board with one gap and the pieces the
level offers. The first is the student's README puzzle; the others are made here, each with the traps the student
names (the shape turned, the shape mirrored, a piece drawn inside a larger blank box, another shape of the same size).
The student's verifier/checks.py, copied unchanged, gives every answer; each puzzle keeps the student's size rules
except case 004, which has no fitting piece. Then checks every plausible mistake changes some case's answer."""

import importlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/puzzle-solver"
OUT = Path.cwd() / "tasks/puzzle-solver"

CASES = {
    "001": ("level_07.txt", "Level 7", ["######", "######", "#...##", "#.####", "######", "######"],
            {"A": ["##", ".#", ".#"], "B": ["###", "#.."], "C": ["####"]},
            "Which of the pieces offered in level 7 fills the gap on the board exactly? The level file is attached. I'm checking the level "
            "is solvable before I ship it."),
    "002": ("level_12.txt", "Level 12", ["#######", "##..###", "###..##", "####.##", "#######"],
            {"A": ["..#", ".##", "##."], "B": ["##.", ".##", "..#"], "C": ["###", "##."]},
            "Playtesting level 12 of my block puzzle and I can't tell which piece goes in the hole. File attached. "
            "Which one is it?"),
    "003": ("level_18.txt", "Level 18", ["########", "########", "##.#####", "##...###", "########"],
            {"A": ["#...", "###."], "B": ["....", ".#..", ".###", "...."], "C": ["..#", "###"],
             "D": ["#..", "#..", "##."]},
            "For level 18 I want to know every piece in the tray that would complete the board, since I'm deciding "
            "whether to make it easier. The level file is attached."),
    "004": ("level_23.txt", "Level 23", ["##########", "#####..###", "#####.####", "####..####", "##########"],
            {"A": ["###", ".#.", ".#."], "B": ["#..", "###", "..#"], "C": ["##.", ".#.", ".##"],
             "D": ["###", "#..", "#.."]},
            "A tester says level 23 can't be finished. Does any of the pieces actually fill the gap? Here's the level."),
    "005": ("level_31.txt", "Level 31",
            ["############", "############", "############", "########.###", "#######...##", "########.###",
             "############"],
            {"A": ["....", "..#.", ".###", "..#."], "B": ["###", ".#.", ".#."], "C": ["#.#", "###"]},
            "Last one for today: which piece completes the board in level 31? File attached."),
}
VERIFIER = '''"""Use case {n} of puzzle-solver: {title}."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("{n}", "{file}")


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("verifier_*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/checks.py", OUT / "verifiers/checks.py")
shutil.copy(HERE / "shapes.py", OUT / "verifiers/shapes.py")
sys.path.insert(0, str(OUT / "verifiers"))
for n, (file, title, board, pieces, prompt) in CASES.items():
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    text = [f"// {title}", "BOARD", *board, ""]
    for name, rows in pieces.items():
        text += [f"PIECE {name}", *rows, ""]
    (folder / file).write_text("\n".join(text), encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, title=title, file=file), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps({
        "prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {file: f"use-cases/files/{n}/{file}"}},
        indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)

import checks  # noqa: E402
import shapes  # noqa: E402

for n, (file, *_rest) in CASES.items():
    level = shapes.read_level(n, file)
    assert checks.puzzle_problem(level) is None or n == "004", (n, checks.puzzle_problem(level))


# The plausible mistakes; each must change some case's answer.
def answer(n, same):
    level = shapes.read_level(n, CASES[n][0])
    target = checks.normal(checks.hole(level))
    found = [p.name for p in level.pieces if same(checks.piece_cells(p), target, p)]
    return found or ["none"]


def any_turn(shape, target, piece, mirror=False):
    shapes_ = [shape, checks.flipped(shape)] if mirror else [shape]
    return any(checks.turned(s, k) == target for s in shapes_ for k in checks.TURNS)


def drawn_box(shape, target, piece):
    hole_box = {(r, c) for r in range(max(r for r, _ in target) + 1) for c in range(max(c for _, c in target) + 1)}
    rows = [(r, c) for r, line in enumerate(piece.rows) for c in range(len(line))]
    return len(piece.rows) * len(piece.rows[0]) == len(hole_box) and {
        (r, c) for r, c in rows if piece.rows[r][c] == "#"} == set(target)


MISTAKES = {
    "a piece allowed to turn": lambda s, t, p: any_turn(s, t, p),
    "a piece allowed to turn or flip": lambda s, t, p: any_turn(s, t, p, mirror=True),
    "a piece compared as drawn, blank box included": drawn_box,
    "only the number of cells compared": lambda s, t, p: len(s) == len(t),
}
for mistake, same in MISTAKES.items():
    caught = [n for n in CASES if answer(n, same) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
