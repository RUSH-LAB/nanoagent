from cachesim import check_trace, replay

EXPECTED = replay([30, 31, 32, 33, 31, 63, 64, 32], 8, 1, 32, "lru")


def check(run):
    return check_trace(run, EXPECTED)
