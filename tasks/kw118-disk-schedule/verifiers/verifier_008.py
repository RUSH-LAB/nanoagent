from disk import check_lines, lines

EXPECTED = lines(256, 204, [255, 14, 208, 204, 249, 35, 255, 0, 182, 201], ["scan", "fcfs", "sstf"], "up")


def check(run):
    return check_lines(run, EXPECTED)
