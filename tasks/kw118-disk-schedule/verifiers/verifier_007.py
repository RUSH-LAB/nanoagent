from disk import check_lines, lines, queue_file

EXPECTED = lines(160, 38, queue_file("007", "queue.csv"), ["scan", "sstf"], "down")


def check(run):
    return check_lines(run, EXPECTED)
