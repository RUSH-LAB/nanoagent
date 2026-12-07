"""Use case 002 of ce52-dungeon-replay-checker: a speedrun claim on the tutorial."""

from dungeon import CASES, answer, check_answer

LEVEL = CASES / "files/002/tutorial.txt"
REPLAY = CASES / "files/002/replay.txt"
EXPECTED = answer(LEVEL, REPLAY)


def check(run):
    return check_answer(run, LEVEL, REPLAY)
