from allocation import check_allocation, expected_lines, read_case

CASE = read_case("006", position=22.5, sector=37.5, cash=12)
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
