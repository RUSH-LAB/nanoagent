"""Use case 009 of trace-router-packet: no route: 10.0.32.0/20 does not cover 10.0.30.20 and there is no default route."""

from router import check_answer, expected

# The packet the message describes: from 10.0.10.50 to 10.0.30.20, SSH, TCP 22.
EXPECTED = expected("009", "10.0.10.50", "10.0.30.20", "tcp", 22)


def check(run):
    return check_answer(run, EXPECTED)
