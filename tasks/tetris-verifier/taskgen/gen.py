"""Writes tetris-verifier: the verifier's copies of the submission's rules.py and search.py, and five puzzles, each a
screenshot of the board (rendered here), with the current piece and the hidden pieces said in the message. Boards
are drawn from a seeded generator and kept only when the plausible mistakes below go wrong on some case.

    python3 gen.py <repo root>
"""

import json
import random
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(sys.argv[1])
SRC = REPO / "submissions/tetris-verifier/verifier"
T = REPO / "tasks/tetris-verifier"
V = T / "verifiers"
V.mkdir(parents=True, exist_ok=True)
shutil.copyfile(SRC / "rules.py", V / "rules.py")
(V / "search.py").write_text((SRC / "search.py").read_text().replace("from .rules import", "from rules import"))
sys.path.insert(0, str(V))

from contract import MoveOutput, TurnInput  # noqa: E402
from rules import HEIGHT, MASKS, TOP_OUT, WIDTH, drop, moves, pack  # noqa: E402
from search import grade  # noqa: E402

COLORS = [(0, 240, 240), (240, 160, 0), (0, 0, 240), (240, 240, 0), (0, 240, 0), (160, 0, 240), (240, 0, 0)]


def optimal_moves(turn):
    """Every move the submission's grade calls optimal."""
    all_moves = [MoveOutput(o, c) for o, c in moves(turn.current)]
    return {(m.orientation, m.column) for m, g in zip(all_moves, grade(turn, *all_moves)) if g["status"] == "optimal"}


def argmins(values):
    low = min(values.values())
    return {move for move, value in values.items() if value == low}


def greedy(turn):
    board = pack(turn.board)
    values = {}
    for o, c in moves(turn.current):
        after, _ = drop(board, turn.current, o, c)
        values[(o, c)] = TOP_OUT if after is None else after.bit_count()
    return argmins(values)


def most_lines(turn):
    board = pack(turn.board)
    values = {}
    for o, c in moves(turn.current):
        after, cleared = drop(board, turn.current, o, c)
        values[(o, c)] = 99 if after is None else -cleared
    return argmins(values)


def caught(turn, right, names):
    """The mistakes whose every pick is a suboptimal (or illegal) move on this puzzle."""
    found = set()
    width = {o: len(cols) for o, cols in enumerate(MASKS[turn.current])}
    picks = {
        "a greedy drop that ignores the coming pieces": lambda: greedy(turn),
        "the most lines cleared": lambda: most_lines(turn),
        "rotation counted counterclockwise": lambda: {((4 - o) % 4, c) for o, c in right},
        "columns counted from 0": lambda: {(o, c - 1) for o, c in right},
    }
    for name in names:
        chosen = picks[name]()
        legal = {(o, c) for o, c in chosen if 0 <= c < width[o]}
        if not legal & right:
            found.add(name)
    return found


def board_rows(rng, height):
    rows = ["." * WIDTH] * (HEIGHT - height)
    for _ in range(height):
        while True:
            row = "".join("#" if rng.random() < 0.7 else "." for _ in range(WIDTH))
            if "." in row and "#" in row:
                break
        rows.append(row)
    return rows


def render(rows, path, rng):
    cell = 40
    image = Image.new("RGB", (WIDTH * cell + 2, HEIGHT * cell + 2), (24, 24, 32))
    draw = ImageDraw.Draw(image)
    for y, row in enumerate(rows):
        for x, mark in enumerate(row):
            box = (x * cell + 1, y * cell + 1, x * cell + cell, y * cell + cell)
            if mark == "#":
                draw.rectangle(box, fill=rng.choice(COLORS), outline=(10, 10, 10), width=2)
            else:
                draw.rectangle(box, outline=(50, 50, 64))
    image.save(path)


# Each case: (current piece, hidden pieces in the order the person names them, the message).
CASES = {
    "001": ("T", ("O", "I"), "Stuck on today's puzzle in my block game. I have a T piece to drop, and the last two pieces are an O and an I but the game won't say which comes first. Where should the T go so I end with the fewest blocks on the board? Screenshot attached."),
    "002": ("L", ("S", "J", "O"), "Puzzle mode again: I'm holding an L, and after it come an S, a J and an O in some order I don't get to see. Best place for the L? Screenshot of the board attached."),
    "003": ("I", ("T",), "One more: I have the long straight piece and then a T is the very last piece. Where do I drop the straight one? Board screenshot is attached."),
    "004": ("Z", ("L", "T"), "Here's the board (screenshot). Current piece is a Z, then an L and a T in unknown order. Which drop for the Z gives the fewest blocks left at the end?"),
    "005": ("S", (), "Last piece of the puzzle, an S. Where does it go to leave the fewest blocks? Screenshot attached."),
}
# The mistake each case's board is drawn to catch (each case is then checked against all of them).
TARGET = {"001": "rotation counted counterclockwise", "002": "the most lines cleared",
          "003": "a greedy drop that ignores the coming pieces",
          "004": "a greedy drop that ignores the coming pieces", "005": "columns counted from 0"}
NEED = set(TARGET.values())
rng = random.Random("tetris")
chosen, covered = {}, set()
for n, (piece, order, prompt) in CASES.items():
    for _ in range(5000):
        rows = board_rows(rng, rng.randint(2, 4))
        turn = TurnInput(rows, piece, sorted(order))
        right = optimal_moves(turn)
        if len(right) <= 3 and caught(turn, right, [TARGET[n]]):
            break
    chosen[n] = rows
    got = caught(turn, right, sorted(NEED))
    covered |= got
    print(n, sorted(got))
missing = NEED - covered
print("NOT CAUGHT:", sorted(missing) or "nothing")
for n, (piece, order, prompt) in CASES.items():
    rows = chosen[n]
    folder = T / f"use-cases/files/{n}"
    folder.mkdir(parents=True, exist_ok=True)
    render(rows, folder / "screenshot.png", random.Random(n))
    (T / f"use-cases/{n}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"screenshot.png": f"use-cases/files/{n}/screenshot.png"}},
        indent=2) + "\n")
    (V / f"verifier_{n}.py").write_text(
        f'"""Use case {n} of tetris-verifier: a {piece} with {", ".join(order) or "nothing"} to come."""\n\n'
        "from drops import check_drop, expected\n\n"
        "# The board in the screenshot (top row first), and what the message says: the piece in hand and the hidden ones.\n"
        f"BOARD = {rows!r}\n"
        f"PIECE, HIDDEN = {piece!r}, {sorted(order)!r}\n"
        "EXPECTED = expected(BOARD, PIECE, HIDDEN)\n\n\n"
        "def check(run):\n    return check_drop(run, BOARD, PIECE, HIDDEN, EXPECTED)\n")
(T / "env").mkdir(exist_ok=True)
(T / "env/.python-version").write_text("3.13.17\n")
(T / "env/pyproject.toml").write_text(
    '[project]\nname = "tetris-verifier"\nversion = "0.1.0"\n'
    'description = "The Python environment of every run of the tetris-verifier task."\n'
    'requires-python = ">=3.13"\ndependencies = ["pillow>=11"]\n')
raise SystemExit(bool(missing))
