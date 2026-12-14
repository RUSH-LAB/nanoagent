"""Use case 009 of dead-end-escape-route: a deep target in a larger portal, with a remembered trap on the page the shortest way passes through."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("009", 'Direct Deposit Updated', [('Payment Settings', 'Quick Edit'), ('Add Bank Account', 'Look Up Routing Number'), ('Benefits', 'Enroll Now')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
