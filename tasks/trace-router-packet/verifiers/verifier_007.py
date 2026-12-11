"""Use case 007 of trace-router-packet: from the internet: the inbound list is checked against the public address before destination NAT."""

from router import check_answer, expected

# The packet the message describes: from 198.51.100.77 to 203.0.113.10, HTTPS, TCP 443.
EXPECTED = expected("007", "198.51.100.77", "203.0.113.10", "tcp", 443)


def check(run):
    return check_answer(run, EXPECTED)
