"""Use case 004 of kw118-cache-trace."""

from cachesim import check_trace, replay

# The cache the person describes: sets, ways per set, block size in bytes, replacement policy.
SETS, WAYS, BLOCK_SIZE, POLICY = 2, 2, 16, "lru"
ADDRESSES = [3, 18, 35, 7, 50, 66, 19, 34, 82, 2, 51, 98]
EXPECTED = replay(ADDRESSES, SETS, WAYS, BLOCK_SIZE, POLICY)


def check(run):
    return check_trace(run, EXPECTED)
