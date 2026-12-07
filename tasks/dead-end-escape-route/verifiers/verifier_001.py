"""Use case 001 of dead-end-escape-route: reach the target in the portal and report a shortest way there."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("001", 'Upgrade Confirmed', [('Workspace Settings', 'Express Lane'), ('Report Builder', 'Quick Checkout'), ('Report Builder', 'Open Special Offers')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
