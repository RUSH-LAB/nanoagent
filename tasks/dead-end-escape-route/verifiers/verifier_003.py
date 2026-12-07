"""Use case 003 of dead-end-escape-route: the target is reached only through the two pages off Home that link to each other."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("003", 'Export Complete', [('Shipping Details', 'Open Community Forum'), ('Shipping Details', 'Quick Checkout'), ('Usage Summary', 'One-Click Finish')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
