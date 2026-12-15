"""Use case 008 of triage-blast-radius: a scraper sends 40% of requests and users of the widest endpoint share a few NAT addresses; the log for seed 328, 20000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("008", 328, 20000)


def check(run):
    return check_answer(run, EXPECTED)
