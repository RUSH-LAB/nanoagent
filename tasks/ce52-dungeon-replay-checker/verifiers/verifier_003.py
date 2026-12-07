"""Use case 003 of ce52-dungeon-replay-checker: off the edge on the boundary test map."""

from dungeon import CASES, answer, check_answer

LEVEL = CASES / "files/003/edge_test.txt"
REPLAY = CASES / "files/003/replay.txt"
EXPECTED = answer(LEVEL, REPLAY)


def check(run):
    return check_answer(run, LEVEL, REPLAY)
