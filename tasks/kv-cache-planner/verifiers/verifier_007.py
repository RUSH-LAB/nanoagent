"""Use case 007 of kv-cache-planner: weights fit (positive usable_bytes) but one 64k sequence does not (max_batch 0)."""

from kv import check_lines, lines

EXPECTED = lines("007", "24 GiB", "2 GiB", 65536, "auto")


def check(run):
    return check_lines(run, EXPECTED)
