"""Use case 010 of kv-cache-planner: MQA (kv_heads=1), omitted optional booleans, decimal 141 GB and 6000 MB."""

from kv import check_lines, lines

EXPECTED = lines("010", "141 GB", "6000 MB", 24576, "bfloat16")


def check(run):
    return check_lines(run, EXPECTED)
