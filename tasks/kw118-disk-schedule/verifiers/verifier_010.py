from disk import check_lines, lines, queue_file

EXPECTED = lines(4096, 2050, queue_file("010", "reads.csv"), ["sstf", "scan", "fcfs"], "down")


def check(run):
    return check_lines(run, EXPECTED)
