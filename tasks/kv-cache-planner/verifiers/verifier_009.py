"""Use case 009 of kv-cache-planner: float32 weights with auto (float32) KV cache, tied embeddings, ignored sliding_window."""

from kv import check_lines, lines

EXPECTED = lines("009", "48 GiB", "2048 MiB", 12288, "auto")


def check(run):
    return check_lines(run, EXPECTED)
