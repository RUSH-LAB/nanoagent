"""Use case 003 of ce52-grid-game-replay-validator: run_1130.log replayed on mines_07.txt."""

from replay import answer, check_answer

EXPECTED = answer("003", "mines_07.txt", "run_1130.log")


def check(run):
    return check_answer(run, EXPECTED)
