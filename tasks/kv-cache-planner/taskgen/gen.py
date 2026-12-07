"""Write kv-cache-planner's configs, verifiers and use cases from the old task; check that every plausible mistake
changes some case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import json
import shutil
import sys
from pathlib import Path

TASK = Path.cwd() / "tasks/kv-cache-planner"
OLD = Path.cwd() / "old-versions/kv-cache-planner/use-cases/files"
sys.path.insert(0, str(TASK / "verifiers"))
import kv  # noqa: E402

CONFIGS = {
    "002": {"architectures": ["LlamaForCausalLM"], "model_type": "llama", "hidden_act": "silu", "hidden_size": 2048,
            "intermediate_size": 5632, "num_hidden_layers": 22, "num_attention_heads": 32, "vocab_size": 32000,
            "max_position_embeddings": 2048, "rms_norm_eps": 1e-05, "torch_dtype": "float16"},
    "005": {"model_type": "mistral", "hidden_size": 1024, "intermediate_size": 4096, "num_hidden_layers": 24,
            "num_attention_heads": 16, "num_key_value_heads": 4, "vocab_size": 50304, "max_position_embeddings": 2048,
            "tie_word_embeddings": True, "torch_dtype": "float32", "rope_scaling": None},
}
# (prompt, GPU memory, reserved memory, context length, KV cache dtype or auto)
CASES = {
    "001": ("I'm serving the model whose config.json is attached on one 80 GiB H100. vLLM keeps about 4 GiB for itself (CUDA context, activations). Each request needs room for 8192 tokens and the KV cache stays in the model's own dtype. How many concurrent sequences can I fit? Please show the sizes along the way.",
            "80 GiB", "4 GiB", 8192, "auto"),
    "002": ("small model on a 24 GB card, keep 1500 MB back for overhead, 4k context (4096 tokens), fp8 KV cache. config.json attached. how many sequences fit?",
            "24 GB", "1500 MB", 4096, "fp8"),
    "003": ("My manager wants to know if we can run this one (config.json) on a single 48 GB workstation GPU with 2 GB held back, 4096-token context, default KV dtype. What's the KV cache size and max batch?",
            "48 GB", "2 GB", 4096, "auto"),
    "004": ("Planning a deployment on a 16384 MiB card, and the runtime reserves 1536 MiB. We need the full 32768-token context per sequence and the KV cache in the model's dtype. Config is in config.json. Work out the parameter count, weight size, KV cache per token and per sequence, what's left over, and how many sequences fit.",
            "16384 MiB", "1536 MiB", 32768, "auto"),
    "005": ("Hi! I fine-tuned a little model and saved it in full precision, the config is attached. I want to run it on a 12 GiB GPU with 512 MiB reserved, but with a float16 KV cache and 16384-token sequences (yes, longer than it was trained on, I'm testing rope scaling separately). How many sequences fit at once?",
            "12 GiB", "512 MiB", 16384, "float16"),
}
UNITS = {"GiB": 1024**3, "GB": 1000**3, "MiB": 1024**2, "MB": 1000**2}
BYTES = {"float32": 4, "bfloat16": 2, "float16": 2, "fp8": 1}


def size(text, mistake):
    number, unit = text.split()
    return int(number) * (1024 ** {"GB": 3, "MB": 2}[unit] if mistake == "decimal-as-binary" and unit in ("GB", "MB") else UNITS[unit])


def plan(c, gpu, reserved, context, kv_dtype, mistake=None):
    hidden, layers, heads, vocab = c["hidden_size"], c["num_hidden_layers"], c["num_attention_heads"], c["vocab_size"]
    kv_heads = heads if mistake == "kv-heads-ignored" else c.get("num_key_value_heads", heads)
    head_dim = hidden // heads if mistake == "head-dim-ignored" else c.get("head_dim", hidden // heads)
    bias = (heads + 2 * kv_heads) * head_dim if c.get("attention_bias") and mistake != "bias-ignored" else 0
    layer = hidden * heads * head_dim + 2 * hidden * kv_heads * head_dim + heads * head_dim * hidden + 3 * hidden * c["intermediate_size"] + 2 * hidden + bias
    tied = c.get("tie_word_embeddings") and mistake != "tie-ignored"
    params = layers * layer + hidden + vocab * hidden + (0 if tied else vocab * hidden)
    weights = params * BYTES[c["torch_dtype"]]
    kv_bytes = BYTES[c["torch_dtype"]] if kv_dtype == "auto" or mistake == "kv-dtype-ignored" else BYTES[kv_dtype]
    token = 2 * layers * kv_heads * head_dim * kv_bytes
    sequence = token * (c["max_position_embeddings"] if mistake == "max-position" else context)
    usable = size(gpu, mistake) - size(reserved, mistake) - weights
    if mistake == "usable-clamped":
        usable = max(usable, 0)
    batch = usable // sequence if usable > 0 else 0
    return [f"{label}: {value}" for label, value in zip(kv.LABELS, (params, weights, token, sequence, usable, batch))]


MISTAKES = ["kv-heads-ignored", "head-dim-ignored", "bias-ignored", "tie-ignored", "kv-dtype-ignored", "max-position",
            "decimal-as-binary", "usable-clamped"]
VERIFIER = '''"""Use case {n} of kv-cache-planner: the six sizes for config.json on the GPU its prompt names."""

from kv import check_lines, lines

# What the prompt says: GPU memory, memory held back, context length, KV cache dtype (auto: the weights' own).
EXPECTED = lines("{n}", {gpu!r}, {reserved!r}, {context}, {kv_dtype!r})


def check(run):
    return check_lines(run, EXPECTED)
'''
caught = {mistake: [] for mistake in MISTAKES}
for n, (prompt, gpu, reserved, context, kv_dtype) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    if n in CONFIGS:
        (folder / "config.json").write_text(json.dumps(CONFIGS[n], indent=2) + "\n", encoding="utf-8")
    else:
        shutil.copy(OLD / n / "config.json", folder / "config.json")
    config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    want = kv.lines(n, gpu, reserved, context, kv_dtype)
    assert plan(config, gpu, reserved, context, kv_dtype) == want, (n, want)
    print(n, " | ".join(want))
    for mistake in MISTAKES:
        if plan(config, gpu, reserved, context, kv_dtype, mistake) != want:
            caught[mistake].append(n)
    (TASK / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, gpu=gpu, reserved=reserved, context=context, kv_dtype=kv_dtype), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"config.json": f"use-cases/files/{n}/config.json"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
for mistake, hits in caught.items():
    print(f"{mistake:18} caught by {', '.join(hits) or 'NONE'}")
    assert hits, mistake
