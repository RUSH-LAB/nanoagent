"""Use case 001 of ce52-dungeon-replay-checker: a bug report on the doors level."""

from dungeon import CASES, answer, check_answer

LEVEL = CASES / "files/001/level02.txt"
REPLAY = CASES / "files/001/replay.txt"
EXPECTED = answer(LEVEL, REPLAY)


def check(run):
    return check_answer(run, LEVEL, REPLAY)
