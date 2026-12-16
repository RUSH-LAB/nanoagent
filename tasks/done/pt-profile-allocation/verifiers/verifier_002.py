"""Use case 002 of pt-profile-allocation: the screen in use-cases/files/002/screen.csv under the message's limits."""

from allocation import check_allocation, expected_lines, read_case

CASE = read_case("002", position=10, sector=30, cash=20)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
