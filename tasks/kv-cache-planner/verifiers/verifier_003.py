"""Use case 003 of kv-cache-planner: the six sizes for config.json on the GPU its prompt names."""

from kv import check_lines, lines

# What the prompt says: GPU memory, memory held back, context length, KV cache dtype (auto: the weights' own).
EXPECTED = lines("003", '48 GB', '2 GB', 4096, 'auto')


def check(run):
    return check_lines(run, EXPECTED)
