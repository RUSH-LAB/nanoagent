"""Use case 005 of pt-profile-allocation: the screen in use-cases/files/005/screen.csv under the message's limits."""

from allocation import check_allocation, expected_lines, read_case

CASE = read_case("005", position=15, sector=25, cash=5)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
