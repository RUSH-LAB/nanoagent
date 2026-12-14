"""Use case 009 of navigation-trap-mapper: URLs that differ only by a query string or a trailing slash are different pages."""

from navmap import check as check_answer
from navmap import solve

START = "https://app.tallyrate.com/"
# The page the message names.
TARGET = "https://app.tallyrate.com/account/security?tab=2fa"
EXPECTED = solve("009", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
