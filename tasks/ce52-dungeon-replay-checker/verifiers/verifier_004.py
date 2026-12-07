"""Use case 004 of ce52-dungeon-replay-checker: one key and two doors in the vault."""

from dungeon import CASES, answer, check_answer

LEVEL = CASES / "files/004/vault.txt"
REPLAY = CASES / "files/004/replay.txt"
EXPECTED = answer(LEVEL, REPLAY)


def check(run):
    return check_answer(run, LEVEL, REPLAY)
