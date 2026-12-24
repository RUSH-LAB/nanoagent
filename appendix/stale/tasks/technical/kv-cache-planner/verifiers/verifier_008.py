"""Use case 008 of kv-cache-planner: 70B weights exceed single 80 GiB GPU (negative usable_bytes, max_batch 0)."""

from kv import check_lines, lines

EXPECTED = lines("008", "80 GiB", "4 GiB", 16384, "bfloat16")


def check(run):
    return check_lines(run, EXPECTED)
