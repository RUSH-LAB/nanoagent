"""Use case 001 of trace-router-packet: the longer prefix beats the default route, and the file share is reachable."""

from router import check_answer, expected

# The packet the message describes: from 10.20.4.37 to 172.16.8.10, the file share, SMB over TCP 445.
EXPECTED = expected("001", "10.20.4.37", "172.16.8.10", "tcp", 445)


def check(run):
    return check_answer(run, EXPECTED)
