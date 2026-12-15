from panel import check_file, expected

CASE = "001"
EXPECTED = expected(CASE, upper=True)


def check(run):
    return check_file(run, CASE)
