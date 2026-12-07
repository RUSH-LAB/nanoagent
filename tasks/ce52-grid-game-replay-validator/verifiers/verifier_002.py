"""Use case 002 of ce52-grid-game-replay-validator: run_0057.log replayed on vault_01.txt."""

from replay import answer, check_answer

EXPECTED = answer("002", "vault_01.txt", "run_0057.log")


def check(run):
    return check_answer(run, EXPECTED)
