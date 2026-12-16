"""Use case 003 of pt-profile-allocation: the screen in use-cases/files/003/screen.csv under the message's limits."""

from allocation import check_allocation, expected_lines, read_case

CASE = read_case("003", position=35, sector=60, cash=0)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
