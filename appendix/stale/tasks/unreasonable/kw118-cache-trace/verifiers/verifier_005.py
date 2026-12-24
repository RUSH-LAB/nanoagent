"""Use case 005 of kw118-cache-trace."""

from cachesim import check_trace, replay, trace_file

# The cache the person describes: sets, ways per set, block size in bytes, replacement policy.
SETS, WAYS, BLOCK_SIZE, POLICY = 4, 2, 64, "fifo"
ADDRESSES = trace_file("005", "trace.txt")
EXPECTED = replay(ADDRESSES, SETS, WAYS, BLOCK_SIZE, POLICY)


def check(run):
    return check_trace(run, EXPECTED)
