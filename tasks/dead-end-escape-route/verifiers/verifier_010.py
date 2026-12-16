"""Use case 010 of dead-end-escape-route: a group of pages with no link home that still has a way out to the target."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("010", 'Seats Transferred', [('Harbor Lights Festival', 'Resell Tickets'), ('Harbor Lights Festival', 'Quick Transfer'), ('Choose Recipient', 'Pick From Contacts')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
