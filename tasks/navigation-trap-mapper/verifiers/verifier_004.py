"""Use case 004 of navigation-trap-mapper: pages reachable from Home that never reach Team members."""

from navmap import check as check_answer
from navmap import solve

START = "https://app.crewnote.co/"
# The page the message names.
TARGET = "https://app.crewnote.co/settings/members"
EXPECTED = solve("004", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
