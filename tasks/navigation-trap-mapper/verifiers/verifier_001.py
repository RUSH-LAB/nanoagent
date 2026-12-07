"""Use case 001 of navigation-trap-mapper: pages reachable from Home that never reach Support Ticket."""

from navmap import check as check_answer
from navmap import solve

START = "https://app.ledgerloft.io/"
# The page the message names.
TARGET = "https://app.ledgerloft.io/support-ticket"
EXPECTED = solve("001", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
