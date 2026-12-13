"""Use case 008 of trace-router-packet: both links to site C are down, so sites A and B send the packet back and forth."""

from router import check_answer, expected

# The packet the message describes: from 10.41.0.20 to 10.43.0.5, the file share, SMB over TCP 445.
EXPECTED = expected("008", "10.41.0.20", "10.43.0.5", "tcp", 445)


def check(run):
    return check_answer(run, EXPECTED)
