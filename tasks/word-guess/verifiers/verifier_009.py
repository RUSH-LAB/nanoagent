"""Use case 009 of word-guess: a beta tester's replay, invalid guesses in between, a guess with three e's against a
word with two, and six attempts used up before the answer is typed."""

import re

from referee import CASES, check_game, expected_lines

REPLAY = (CASES / "009/replay.txt").read_text(encoding="utf-8")
ANSWER = re.search(r"^answer: (\S+)$", REPLAY, re.M).group(1)
GUESSES = re.findall(r'^\d\d:\d\d:\d\d typed "(.*)"$', REPLAY, re.M)
EXPECTED = expected_lines("009", ANSWER, GUESSES)


def check(run):
    return check_game(run, "009", ANSWER, GUESSES)
