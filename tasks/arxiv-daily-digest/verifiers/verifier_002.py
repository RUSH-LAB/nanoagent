"""Use case 002 of arxiv-daily-digest: the watchlist's papers first submitted on 2024-03-12."""

from digest import check as check_digest
from digest import solve

EXPECTED = solve("002", "2024-03-12")


def check(run):
    return check_digest(run, EXPECTED)
