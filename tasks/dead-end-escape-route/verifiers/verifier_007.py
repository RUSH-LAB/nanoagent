"""Use case 007 of dead-end-escape-route: the obvious link to the target is broken though nobody said so, and the way round goes through another section."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("007", 'Transcript Requested', [('Holds', 'Pay Hold Balance'), ('Transcript Options', 'Paper Copy')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
