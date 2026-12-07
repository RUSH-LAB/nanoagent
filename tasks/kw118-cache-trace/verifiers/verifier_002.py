"""Use case 002 of kw118-cache-trace."""

from cachesim import check_trace, replay

# The cache the person describes: sets, ways per set, block size in bytes, replacement policy.
SETS, WAYS, BLOCK_SIZE, POLICY = 1, 3, 4, "fifo"
ADDRESSES = [0, 4, 8, 0, 12, 16, 0, 8, 20]
EXPECTED = replay(ADDRESSES, SETS, WAYS, BLOCK_SIZE, POLICY)


def check(run):
    return check_trace(run, EXPECTED)
