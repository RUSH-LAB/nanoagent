"""Use case 003 of navigation-trap-mapper: pages reachable from Home that never reach API Tokens."""

from navmap import check as check_answer
from navmap import solve

START = "https://dash.pipewell.com/"
# The page the message names.
TARGET = "https://dash.pipewell.com/api-tokens"
EXPECTED = solve("003", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
