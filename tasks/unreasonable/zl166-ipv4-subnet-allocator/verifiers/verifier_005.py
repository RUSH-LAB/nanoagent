"""Use case 005 of zl166-ipv4-subnet-allocator: each subnet carved from 10.0.9.0/26."""

from subnets import answer, check_answer

# The block and the subnets the prompt asks for: (name, hosts).
NEEDS = [('iot', 2), ('guest', 2), ('lab', 2), ('kiosk', 1), ('backup', 13), ('voice', 14)]
EXPECTED = answer('10.0.9.0/26', NEEDS)


def check(run):
    return check_answer(run, EXPECTED)
