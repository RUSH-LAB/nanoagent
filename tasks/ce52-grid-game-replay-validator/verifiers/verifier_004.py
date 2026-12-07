"""Use case 004 of ce52-grid-game-replay-validator: run_0789.log replayed on garden_02.txt."""

from replay import answer, check_answer

EXPECTED = answer("004", "garden_02.txt", "run_0789.log")


def check(run):
    return check_answer(run, EXPECTED)
