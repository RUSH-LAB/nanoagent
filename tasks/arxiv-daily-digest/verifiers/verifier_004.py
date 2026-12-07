"""Use case 004 of arxiv-daily-digest: the watchlist's papers first submitted on 2024-02-08."""

from digest import check as check_digest
from digest import solve

EXPECTED = solve("004", "2024-02-08")


def check(run):
    return check_digest(run, EXPECTED)
