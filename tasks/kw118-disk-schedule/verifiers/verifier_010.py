from disk import check_lines, lines

QUEUE = [3090, 960, 3094, 964, 3100, 952, 3088, 948, 3104, 975, 3072, 947, 3076, 980, 3108, 944, 3070, 983]
EXPECTED = lines(4096, 2050, QUEUE, ["sstf", "scan", "fcfs"], "down")


def check(run):
    return check_lines(run, EXPECTED)
