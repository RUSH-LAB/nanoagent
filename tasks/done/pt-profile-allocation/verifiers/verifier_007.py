from allocation import check_allocation, expected_lines, read_case

CASE = read_case("007", position=30, sector=40, cash=25)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
