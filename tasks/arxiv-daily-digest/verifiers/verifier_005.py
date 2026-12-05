"""Use case 005 of arxiv-daily-digest: the watchlist's papers first submitted on 2024-07-02."""

from digest import check as check_digest
from digest import solve

EXPECTED = solve("005", "2024-07-02")


def check(run):
    return check_digest(run, EXPECTED)
