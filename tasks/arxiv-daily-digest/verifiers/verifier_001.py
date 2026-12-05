"""Use case 001 of arxiv-daily-digest: the watchlist's papers first submitted on 2024-03-19."""

from digest import check as check_digest
from digest import solve

EXPECTED = solve("001", "2024-03-19")


def check(run):
    return check_digest(run, EXPECTED)
