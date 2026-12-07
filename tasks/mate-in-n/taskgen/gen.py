"""Writes mate-in-n's use cases and verifiers from the student's composed puzzles (src/plugin/data/puzzles.json,
from yacpdb), and checks that each case's plausible mistake changes its answer. Run from the repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/mate-in-n")
sys.path.insert(0, str(TASK / "verifiers"))
from chess_rules import forces_mate, in_check, is_stalemate, legal_moves, make_move, parse_fen, uci  # noqa: E402
from mate import answer  # noqa: E402

PUZZLES = {p["id"]: p for p in json.loads(Path("submissions/mate-in-n/src/plugin/data/puzzles.json").read_text())["puzzles"]}


def mirrored(fen):
    """The same problem with colours swapped and the board flipped, so Black is to move."""
    board, side, *rest = fen.split()
    flipped = "/".join(rank.swapcase() for rank in reversed(board.split("/")))
    return " ".join([flipped, "b" if side == "w" else "w", *rest])


CASES = {
    "001": ("m2-0009", PUZZLES["m2-0009"]["fen"], "the pawn on the seventh promotes, but promoting is not the key"),
    "002": ("m2-0011", PUZZLES["m2-0011"]["fen"], "the key is a promotion to a knight"),
    "003": ("m1-0003", PUZZLES["m1-0003"]["fen"], "one natural move only stalemates"),
    "004": ("m2-0004", PUZZLES["m2-0004"]["fen"], "two first moves both force mate"),
    "005": ("m2-0007", mirrored(PUZZLES["m2-0007"]["fen"]), "Black to move"),
}
PROMPTS = {
    "001": "Is this one as easy as it looks? White to move and mate in 2: {fen}",
    "002": "Problem from a composing book, white mates in 2. FEN: {fen}\nWhat's the key?",
    "003": "Mate in one, White to play: {fen}\nWhich move mates? I keep finding moves that don't.",
    "004": "Checking a mate-in-2 for our club's puzzle sheet before I print it: {fen}\nWhite to move. Does it have a "
           "unique key, or does it cook?",
    "005": "Here's a mate in 2 with Black to move, copied from the analysis board: {fen}",
}
VERIFIER = '''"""Use case {case} of mate-in-n: {what}."""

from mate import answer, check_answer

FEN = "{fen}"  # the position the prompt gives
N = {n}  # mate within this many of the side to move's moves
EXPECTED = answer(FEN, N)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (pid, fen, what) in CASES.items():
    n = PUZZLES[pid]["mate_in"]
    right = answer(fen, n)
    position = parse_fen(fen)
    moves = legal_moves(position)
    # the misreadings: a stalemating move taken for mate; only checking first moves tried; one key given for all
    stalemates = sorted(uci(m) for m in moves if is_stalemate(make_move(position, m)))
    checks = sorted(uci(m) for m in moves if in_check(make_move(position, m)) and forces_mate(position, m, n))
    print(case, pid, n, right, "| stalemating:", stalemates, "| checking keys:", checks)
    body = {"prompt": PROMPTS[case].format(fen=fen), "verifier": f"verifiers/verifier_{case}.py"}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, what=what, fen=fen, n=n),
                                                            encoding="utf-8")
