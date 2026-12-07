"""Use case 004 of zl166-ipv4-subnet-allocator: each subnet carved from 172.16.4.0/23."""

from subnets import answer, check_answer

# The block and the subnets the prompt asks for: (name, hosts).
NEEDS = [('sales', 30), ('support', 31), ('eng', 62), ('finance', 6), ('hr', 6)]
EXPECTED = answer('172.16.4.0/23', NEEDS)


def check(run):
    return check_answer(run, EXPECTED)
