"""Use case 001 of triage-similar-incidents: the inventory team's history; one past incident repeats the new one."""

from similar import check as check_answer
from similar import closest

NOTES = 'inventory-db primary at 100% CPU since 16:20 UTC. Slow query log is full of the stock reconciliation query doing a sequential scan on stock_levels. Replication lag on both replicas is above 90 seconds and product pages are showing stale stock counts.'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("001", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
