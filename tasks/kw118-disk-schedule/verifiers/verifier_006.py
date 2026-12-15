from disk import check_lines, lines

EXPECTED = lines(128, 64, [64, 72, 64, 56, 80, 64, 48, 56, 72], ["sstf", "fcfs"], "up")


def check(run):
    return check_lines(run, EXPECTED)
