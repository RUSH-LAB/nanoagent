from allocation import check_allocation, expected_lines, read_case

CASE = read_case("008", position=18, sector=45, cash=8)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
