"""Use case 004 of pt-profile-allocation: the screen in use-cases/files/004/screen.csv under the message's limits."""

from allocation import check_allocation, expected_lines, read_case

CASE = read_case("004", position=20, sector=40, cash=10)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
