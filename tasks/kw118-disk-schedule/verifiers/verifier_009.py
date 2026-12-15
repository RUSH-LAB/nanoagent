from disk import check_lines, lines, queue_file

EXPECTED = lines(100, 41, queue_file("009", "requests.csv"), ["sstf"], "up")


def check(run):
    return check_lines(run, EXPECTED)
