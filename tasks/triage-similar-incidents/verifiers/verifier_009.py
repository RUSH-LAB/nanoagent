"""Use case 009 of triage-similar-incidents: the platform team's history; hyphenated names split into words decide the match."""

from similar import check as check_answer
from similar import closest

NOTES = 'us-east-1 read-only replica cache-27 out of sync with the primary. read-after-write checks failing on user-profile pages, sessions served stale data.'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("009", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
