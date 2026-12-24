"""Use case 001 of zl166-ipv4-subnet-allocator: each subnet carved from 10.20.30.0/24."""

from subnets import answer, check_answer

# The block and the subnets the prompt asks for: (name, hosts).
NEEDS = [('api', 60), ('batch', 20), ('db', 14), ('cache', 6), ('admin', 2), ('vpn', 2), ('dns', 1), ('ntp', 1)]
EXPECTED = answer('10.20.30.0/24', NEEDS)


def check(run):
    return check_answer(run, EXPECTED)
