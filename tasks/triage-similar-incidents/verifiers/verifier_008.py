"""Use case 008 of triage-similar-incidents: the payments team's history; the match was filed under another service than a same-service decoy."""

from similar import check as check_answer
from similar import closest

NOTES = 'Apple Pay payments failing with a merchant validation error since 10:12. The merchant identity certificate expired overnight and the payment sheet closes right after opening.'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("008", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
