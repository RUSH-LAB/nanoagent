"""Use case 010 of trace-router-packet: the interface names an access list that is not defined, which permits everything."""

from router import check_answer, expected

# The packet the message describes: from 172.20.5.44 to 172.21.9.12, remote desktop, TCP 3389.
EXPECTED = expected("010", "172.20.5.44", "172.21.9.12", "tcp", 3389)


def check(run):
    return check_answer(run, EXPECTED)
