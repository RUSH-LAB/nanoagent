"""Use case 009 of triage-blast-radius: the widest endpoint is widest only with its 599 and 501 responses; the log for seed 439, 11000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("009", 439, 11000)


def check(run):
    return check_answer(run, EXPECTED)
