"""Use case 005 of ce52-dungeon-replay-checker: a long bot run through the catacomb."""

from dungeon import CASES, answer, check_answer

LEVEL = CASES / "files/005/catacomb.txt"
REPLAY = CASES / "files/005/replay.txt"
EXPECTED = answer(LEVEL, REPLAY)


def check(run):
    return check_answer(run, LEVEL, REPLAY)
