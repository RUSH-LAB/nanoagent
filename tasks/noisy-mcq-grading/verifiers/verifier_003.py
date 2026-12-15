from marking import check_file, solve

EXPECTED = solve("003")


def check(run):
    return check_file(run, EXPECTED)
