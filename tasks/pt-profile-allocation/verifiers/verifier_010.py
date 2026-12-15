from allocation import check_allocation, expected_lines, read_case

CASE = read_case("010", position=16, sector=25, cash=63)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
