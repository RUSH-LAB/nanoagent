"""Use case 006 of kv-cache-planner: MHA default kv_heads, custom head_dim, attention_bias, fp8 KV, mixed GB/MiB."""

from kv import check_lines, lines

EXPECTED = lines("006", "40 GB", "2048 MiB", 8192, "fp8")


def check(run):
    return check_lines(run, EXPECTED)
