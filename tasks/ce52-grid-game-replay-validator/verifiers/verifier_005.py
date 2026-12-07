"""Use case 005 of ce52-grid-game-replay-validator: run_0413.log replayed on crypt_03.txt."""

from replay import answer, check_answer

EXPECTED = answer("005", "crypt_03.txt", "run_0413.log")


def check(run):
    return check_answer(run, EXPECTED)
