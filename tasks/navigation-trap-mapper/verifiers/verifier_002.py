"""Use case 002 of navigation-trap-mapper: pages reachable from Home that never reach Security keys."""

from navmap import check as check_answer
from navmap import solve

START = "https://console.vaultbridge.dev/"
# The page the message names.
TARGET = "https://console.vaultbridge.dev/settings/security-keys"
EXPECTED = solve("002", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
