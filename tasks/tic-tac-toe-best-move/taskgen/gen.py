"""Writes tasks/tic-tac-toe-best-move: python3 gen.py <repo>. Each case is one of the student's boards
(verifier/boards.py), described in words in the message, with exactly one best move, so every other move changes
the answer. The verifier recomputes the best move by searching the whole game (ttt.py); this script checks it
against the student's answers."""

import json
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/tic-tac-toe-best-move"
OUT = REPO / "tasks/tic-tac-toe-best-move"
HERE = Path(__file__).resolve().parent

CASES = {
    "001": {
        "board": 3,
        "prompt": "Playing noughts and crosses with my niece and she's got me stuck. I'm X and it's my turn. The top "
                  "row is O, O, X from left to right. The middle row is X, then an empty centre, then O. The bottom "
                  "row is empty, X, empty. Where should I go?",
    },
    "002": {
        "board": 39,
        "prompt": "Quick tic tac toe question. I'm X and it's my move. I have the top middle square and the bottom "
                  "left corner. O has the left and right squares of the middle row. Everything else is open. What's my "
                  "best move?",
    },
    "003": {
        "board": 22,
        "prompt": "I'm writing a little tic tac toe bot and want to sanity check one position by hand. X has the top "
                  "right corner and the left square of the middle row. O has the bottom right corner. It's O's turn. "
                  "Which move is best for O?",
    },
    "004": {
        "board": 47,
        "prompt": "We play tic tac toe on a 4 by 4 grid where you need four in a row, across, down or corner to corner. "
                  "I'm X and it's my turn. Top row: an O in the far left square, the rest empty. Second row: O, O, O, "
                  "then my X on the right. Third row: O, X, empty, X. Bottom row: X, empty, X, empty. What should I "
                  "play?",
    },
    "005": {
        "board": 44,
        "prompt": "Four in a row on a 4 by 4 board against my brother, and he's looking far too pleased with himself. "
                  "I'm O and it's my go. Top row: just an X in the second square from the left. Second row: empty, X, "
                  "O, O. Third row: empty, empty, X, empty. Bottom row: O in the far left square, two empties, and an "
                  "X in the far right. Where do I go?",
    },
}

VERIFIER = '''"""Verifier for tic-tac-toe-best-move case {n}: the student's board {board}, {kind} for {player} (ttt.py)."""

from ttt import answer, check_answer

ROWS = {rows!r}
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
'''

sys.path[:0] = [str(HERE), str(STUDENT)]
import ttt  # noqa: E402
from verifier.boards import BOARDS  # noqa: E402

shutil.copy(HERE / "ttt.py", OUT / "verifiers/ttt.py")
for n, spec in CASES.items():
    truth = BOARDS[spec["board"]]
    rows = list(truth["rows"])
    best = ttt.best_moves(rows)
    assert best == list(truth["best"]) and len(best) == 1 and len(truth["legal"]) > 1, (n, best, truth)
    assert ttt.to_move("".join(rows)) == truth["to_move"]
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py"}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, board=spec["board"], kind=truth["kind"], player=truth["to_move"], rows=rows), encoding="utf-8")
    print(n, rows, truth["to_move"], truth["kind"], truth["outcome"], ttt.answer(rows), "legal", truth["legal"])
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
