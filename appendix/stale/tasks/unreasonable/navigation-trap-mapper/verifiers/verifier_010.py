"""Use case 010 of navigation-trap-mapper: a bigger shop with several separate trap regions and a page reachable only from inside one."""

from navmap import check as check_answer
from navmap import solve

START = "https://shop.greenbasket.com/"
# The page the message names.
TARGET = "https://shop.greenbasket.com/account/orders"
EXPECTED = solve("010", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
