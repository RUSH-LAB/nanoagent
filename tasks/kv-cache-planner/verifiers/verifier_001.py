"""Use case 001 of kv-cache-planner: the six sizes for config.json on the GPU its prompt names."""

from kv import check_lines, lines

# What the prompt says: GPU memory, memory held back, context length, KV cache dtype (auto: the weights' own).
EXPECTED = lines("001", '80 GiB', '4 GiB', 8192, 'auto')


def check(run):
    return check_lines(run, EXPECTED)
