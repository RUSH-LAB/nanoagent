"""Use case 010 of triage-similar-incidents: the search team's history; the notes are two words long."""

from similar import check as check_answer
from similar import closest

NOTES = 'Disk full'  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("010", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
