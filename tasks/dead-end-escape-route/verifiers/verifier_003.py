"""Use case 003 of dead-end-escape-route: the target sits behind two export pages deep in Settings that link to each other."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("003", 'Export Complete', [('Reports', 'Quick Export'), ('Saved Reports', 'Schedule Export'), ('Data and Privacy', 'Delete Account')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
