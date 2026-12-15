from disk import check_lines, lines

EXPECTED = lines(160, 38, [110, 44, 120, 42, 77, 109], ["scan"], "down")


def check(run):
    return check_lines(run, EXPECTED)
