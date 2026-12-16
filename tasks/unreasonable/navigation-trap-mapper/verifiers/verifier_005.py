"""Use case 005 of navigation-trap-mapper: pages reachable from Home that never reach Saved searches."""

from navmap import check as check_answer
from navmap import solve

START = "https://www.shelfscout.com/"
# The page the message names.
TARGET = "https://www.shelfscout.com/saved-searches"
EXPECTED = solve("005", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
