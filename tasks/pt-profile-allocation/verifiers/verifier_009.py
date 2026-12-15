from allocation import check_allocation, expected_lines, read_case

CASE = read_case("009", position=15, sector=30, cash=10)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
