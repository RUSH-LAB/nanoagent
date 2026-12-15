from cachesim import check_trace, replay, trace_file

EXPECTED = replay(trace_file("007", "tile.loads"), 4, 4, 64, "lru")


def check(run):
    return check_trace(run, EXPECTED)
