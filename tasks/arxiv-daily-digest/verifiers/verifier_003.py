"""Use case 003 of arxiv-daily-digest: the watchlist's papers first submitted on 2024-05-28."""

from digest import check as check_digest
from digest import solve

EXPECTED = solve("003", "2024-05-28")


def check(run):
    return check_digest(run, EXPECTED)
