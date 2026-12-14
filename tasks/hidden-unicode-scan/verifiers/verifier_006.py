"""Use case 006 of hidden-unicode-scan: clean multilingual document with false-positive decoys (answer: none)."""

from hidden import answer, check_answer

NAME = "bilingual_notes.txt"
EXPECTED = answer("006", NAME)


def check(run):
    return check_answer(run, "006", NAME)
