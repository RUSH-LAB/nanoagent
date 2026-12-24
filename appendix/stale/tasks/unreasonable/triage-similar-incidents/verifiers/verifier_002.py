"""Use case 002 of triage-similar-incidents: the logistics team's history; a later write-up of the same failure shares the words but not the phrases."""

from similar import check as check_answer
from similar import closest

NOTES = 'shipping-tracker stopped updating parcel statuses at 09:15. The carrier webhook endpoint is returning 401 and the queue of unprocessed carrier events keeps growing. Looks like the carrier rotated the signing secret again.'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("002", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
