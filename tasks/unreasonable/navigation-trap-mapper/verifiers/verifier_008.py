"""Use case 008 of navigation-trap-mapper: a quiz loop with no way out, pages leading only into it, self-links and repeated links."""

from navmap import check as check_answer
from navmap import solve

START = "https://learn.brightquill.edu/"
# The page the message names.
TARGET = "https://learn.brightquill.edu/grades"
EXPECTED = solve("008", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
