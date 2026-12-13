"""Use case 006 of trace-router-packet: the outbound list sees the NAT-translated source, so the permit for the inside address never matches."""

from router import check_answer, expected

# The packet the message describes: from 10.30.1.37 to 198.51.100.20, HTTPS, TCP 443.
EXPECTED = expected("006", "10.30.1.37", "198.51.100.20", "tcp", 443)


def check(run):
    return check_answer(run, EXPECTED)
