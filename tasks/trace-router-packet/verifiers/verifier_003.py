"""Use case 003 of trace-router-packet: ping meets the implicit deny of a list that permits only web and DNS."""

from router import check_answer, expected

# The packet the message describes: from 192.168.10.10 to 192.168.30.10, ping, ICMP.
EXPECTED = expected("003", "192.168.10.10", "192.168.30.10", "icmp")


def check(run):
    return check_answer(run, EXPECTED)
