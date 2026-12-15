"""Use case 007 of triage-similar-incidents: the orders team's history; a long postmortem holds the notes word for word and loses to a close rewording."""

from similar import check as check_answer
from similar import closest

NOTES = 'orders-consumer lag on the payments topic passed 500k messages. Consumers keep rebalancing every few minutes because max.poll.interval.ms is exceeded while processing large batches.'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("007", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
