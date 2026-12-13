"""Use case 002 of trace-router-packet: an explicit deny decides before a later permit for the same host."""

from router import check_answer, expected

# The packet the message describes: from 10.50.1.15 to 10.60.2.20, SSH, TCP 22.
EXPECTED = expected("002", "10.50.1.15", "10.60.2.20", "tcp", 22)


def check(run):
    return check_answer(run, EXPECTED)
