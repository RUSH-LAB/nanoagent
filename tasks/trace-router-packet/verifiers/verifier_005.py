"""Use case 005 of trace-router-packet: the far end of the primary link is shut, so the link is down and the floating static route carries the packet."""

from router import check_answer, expected

# The packet the message describes: from 10.10.3.25 to 10.80.5.40, HTTPS, TCP 443.
EXPECTED = expected("005", "10.10.3.25", "10.80.5.40", "tcp", 443)


def check(run):
    return check_answer(run, EXPECTED)
