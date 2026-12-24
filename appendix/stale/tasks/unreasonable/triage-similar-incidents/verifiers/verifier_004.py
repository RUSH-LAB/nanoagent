"""Use case 004 of triage-similar-incidents: the billing team's history; the same alert was filed twice, so two incidents tie."""

from similar import check as check_answer
from similar import closest

NOTES = 'billing-batch invoice run stuck at 0 percent since 01:00. The job is waiting on a lock in billing-db held by the ledger export, and no invoices have been emailed yet.'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("004", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
