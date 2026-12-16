"""Use case 006 of navigation-trap-mapper: a well-linked console where every page reachable from Home can still reach Webhooks: none, though sitemap-only pages cannot."""

from navmap import check as check_answer
from navmap import solve

START = "https://console.driftly.dev/"
# The page the message names.
TARGET = "https://console.driftly.dev/settings/webhooks"
EXPECTED = solve("006", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
