"""Use case 002 of zl166-ipv4-subnet-allocator: each subnet carved from 192.168.10.0/24."""

from subnets import answer, check_answer

# The block and the subnets the prompt asks for: (name, hosts).
NEEDS = [('floor1', 100), ('floor2', 50), ('printers', 10), ('cameras', 25), ('servers', 12), ('mgmt', 5)]
EXPECTED = answer('192.168.10.0/24', NEEDS)


def check(run):
    return check_answer(run, EXPECTED)
