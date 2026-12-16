"""Use case 007 of navigation-trap-mapper: the target is linked only from sitemap pages nobody reaches, so every page reachable from Home is a dead end, Home too."""

from navmap import check as check_answer
from navmap import solve

START = "https://www.oatandember.com/"
# The page the message names.
TARGET = "https://www.oatandember.com/catering/request"
EXPECTED = solve("007", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
