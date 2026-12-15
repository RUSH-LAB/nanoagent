"""Use case 006 of triage-similar-incidents: the search team's history; the same notes were filed twice with different case and punctuation."""

from similar import check as check_answer
from similar import closest

NOTES = 'search-api p99 latency above 2 seconds since 09:40. The products-v4 index has 3 replicas stuck in INITIALIZING after the node rotation, and queries are falling back to the primary shards only.'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("006", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
