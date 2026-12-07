"""Use case 001 of ce52-grid-game-replay-validator: run_0412.log replayed on crypt_03.txt."""

from replay import answer, check_answer

EXPECTED = answer("001", "crypt_03.txt", "run_0412.log")


def check(run):
    return check_answer(run, EXPECTED)
