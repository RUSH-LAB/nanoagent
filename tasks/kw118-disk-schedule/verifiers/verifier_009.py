from disk import check_lines, lines

EXPECTED = lines(100, 41, [47, 58, 40, 33, 26, 19, 54, 12, 5, 61], ["sstf"], "up")


def check(run):
    return check_lines(run, EXPECTED)
