"""Use case 009 of minesweeper-verifier: the board and order in an unfinished regression test; a loss with only one
safe cell still covered, after a mid-game flood."""

import ast

from replay import CASES, check_answer, expected

TEST = ast.parse((CASES / "009/test_replay.py").read_text(encoding="utf-8"))
VALUES = {node.targets[0].id: ast.literal_eval(node.value) for node in ast.walk(TEST)
          if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("mines", "first_click", "order")}
EXPECTED = expected(set(VALUES["mines"]), VALUES["first_click"], VALUES["order"])


def check(run):
    return check_answer(run, EXPECTED)
