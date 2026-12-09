"""Use case 008 of word-guess: a bug report from a French keyboard: accented letters, punctuation and a trailing space
make guesses invalid, and the answer typed with capitals still solves it."""

import json

from referee import CASES, check_game, expected_lines

REPORT = json.loads((CASES / "008/bug-report.json").read_text(encoding="utf-8"))
ANSWER = REPORT["puzzle"]["answer"]
GUESSES = REPORT["typed"]
EXPECTED = expected_lines("008", ANSWER, GUESSES)


def check(run):
    return check_game(run, "008", ANSWER, GUESSES)
