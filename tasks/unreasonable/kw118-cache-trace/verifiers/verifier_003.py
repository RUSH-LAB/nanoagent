"""Use case 003 of kw118-cache-trace."""

from cachesim import check_trace, replay

# The cache the person describes: sets, ways per set, block size in bytes, replacement policy.
SETS, WAYS, BLOCK_SIZE, POLICY = 4, 1, 16, "lru"
ADDRESSES = [0, 32, 64, 16, 96, 0, 128, 32, 80, 64]
EXPECTED = replay(ADDRESSES, SETS, WAYS, BLOCK_SIZE, POLICY)


def check(run):
    return check_trace(run, EXPECTED)
