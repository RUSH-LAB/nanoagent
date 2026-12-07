"""Use case 002 of kv-cache-planner: the six sizes for config.json on the GPU its prompt names."""

from kv import check_lines, lines

# What the prompt says: GPU memory, memory held back, context length, KV cache dtype (auto: the weights' own).
EXPECTED = lines("002", '24 GB', '1500 MB', 4096, 'fp8')


def check(run):
    return check_lines(run, EXPECTED)
