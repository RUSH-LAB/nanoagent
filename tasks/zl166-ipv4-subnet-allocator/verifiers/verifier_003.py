"""Use case 003 of zl166-ipv4-subnet-allocator: each subnet carved from 10.48.0.0/21."""

from subnets import answer, check_answer, request_sheet

NEEDS = request_sheet("003", "vlan_requests.csv")
EXPECTED = answer('10.48.0.0/21', NEEDS)


def check(run):
    return check_answer(run, EXPECTED)
