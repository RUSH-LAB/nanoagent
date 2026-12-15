from cachesim import check_trace, replay

EXPECTED = replay([0, 8, 16, 24, 32, 40, 7, 15, 48, 56, 23, 31, 64, 72, 0, 8], 2, 3, 8, "fifo")


def check(run):
    return check_trace(run, EXPECTED)
