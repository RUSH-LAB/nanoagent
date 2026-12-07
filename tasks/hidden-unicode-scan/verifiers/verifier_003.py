"""Use case 003 of hidden-unicode-scan: an instruction smuggled in tag characters, and a flag whose tags are part of an emoji."""

from hidden import answer, check_answer

NAME = "review_task.txt"
EXPECTED = answer("003", NAME)


def check(run):
    return check_answer(run, "003", NAME)
