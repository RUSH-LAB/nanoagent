"""For each case: the checks that are not mate (the tempting wrong answers) and, for promotions, which pieces mate.

    cd tasks/chess-best-move/verifiers && uv run --project ../env python ../taskgen/mutants.py
"""

import importlib
import re

from mates import position, without_rights

for n in ["001", "002", "003", "004", "005"]:
    text = open(f"verifier_{n}.py").read()
    fen, first = re.search(r'expected\("([^"]+)", "([^"]+)"\)', text).groups()
    board = without_rights(position(fen, first))
    right = importlib.import_module(f"verifier_{n}").EXPECTED[0].split()[1]
    checks, stalemates = [], []
    for move in board.legal_moves:
        board.push(move)
        if board.is_check() and not board.is_checkmate():
            checks.append(move.uci())
        if board.is_stalemate():
            stalemates.append(move.uci())
        board.pop()
    print(n, "right", right, "| checks that are not mate:", sorted(checks), "| stalemates:", sorted(stalemates))
    promotions = [move.uci() for move in board.legal_moves if move.promotion]
    print('   promotions that do not mate:', [move for move in promotions if move != right])
    assert checks or [move for move in promotions if move != right], n
