"""Use case 005 of kv-cache-planner: the six sizes for config.json on the GPU its prompt names."""

from kv import check_lines, lines

# What the prompt says: GPU memory, memory held back, context length, KV cache dtype (auto: the weights' own).
EXPECTED = lines("005", '12 GiB', '512 MiB', 16384, 'float16')


def check(run):
    return check_lines(run, EXPECTED)
