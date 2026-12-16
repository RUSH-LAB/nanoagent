"""Use case 003 of triage-similar-incidents: the recommendations team's history; a postmortem quotes the alert and goes on about a second incident."""

from similar import check as check_answer
from similar import closest

NOTES = 'FIRING FeatureStoreLatencyHigh: recommendation-engine feature lookups p99 above 200 ms, fallback rate 100%. Every user is getting the bestsellers fallback list, and feature-store-redis evictions have been climbing since the 11:00 batch load.'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("003", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
