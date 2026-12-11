"""Use case 004 of trace-router-packet: the list that looks like the culprit filters the other direction, so the packet is delivered."""

from router import check_answer, expected

# The packet the message describes: from 10.1.20.55 to 10.1.40.10, TCP port 9100.
EXPECTED = expected("004", "10.1.20.55", "10.1.40.10", "tcp", 9100)


def check(run):
    return check_answer(run, EXPECTED)
