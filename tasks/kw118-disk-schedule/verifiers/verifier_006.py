from disk import check_lines, lines, queue_file

EXPECTED = lines(128, 64, queue_file("006", "pending.csv"), ["sstf", "fcfs"], "up")


def check(run):
    return check_lines(run, EXPECTED)
