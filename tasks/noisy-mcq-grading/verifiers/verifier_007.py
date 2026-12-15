from marking import check_file, solve

EXPECTED = solve("007")


def check(run):
    return check_file(run, EXPECTED)
