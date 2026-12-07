---
name: plan-kv-cache
description: From a model's Hugging Face config.json and a GPU, work out the weights' size, the KV cache per token and per sequence, and how many sequences fit.
---

# Plan a model's KV cache on a GPU

Do every step in exact integer arithmetic (a script or calculator), never by estimate.

## Read the config

- hidden = `hidden_size`, layers = `num_hidden_layers`, heads = `num_attention_heads`, inter = `intermediate_size`, vocab = `vocab_size`.
- kv_heads = `num_key_value_heads`, or heads when the config has none.
- head_dim = `head_dim` when the config gives it, otherwise hidden // heads.
- `attention_bias` and `tie_word_embeddings` are false when not set. Ignore every other key (`max_position_embeddings`, `sliding_window`, `rope_*`, ...).

## Parameters and weights

One layer = hidden·heads·head_dim (q) + 2·hidden·kv_heads·head_dim (k and v) + heads·head_dim·hidden (o) + 3·hidden·inter (gate, up, down) + 2·hidden (two norms), plus (heads + 2·kv_heads)·head_dim when `attention_bias` is true.

parameters = layers·(one layer) + hidden (final norm) + vocab·hidden (embeddings) + vocab·hidden (lm_head), where the lm_head adds nothing when `tie_word_embeddings` is true.

Bytes per value: float32 4, bfloat16 2, float16 2, fp8 1. weight bytes = parameters × the bytes of `torch_dtype`.

## KV cache

The KV cache's dtype is the one asked for, or `torch_dtype` when it is "auto" or not said.

- KV bytes per token = 2 (key and value) × layers × kv_heads × head_dim × the bytes of the KV cache's dtype.
- KV bytes per sequence = KV bytes per token × the context length asked for (not the config's `max_position_embeddings`).

## What fits

Units: GiB = 1024³ bytes, GB = 1000³, MiB = 1024², MB = 1000².

- usable bytes = GPU memory − reserved memory − weight bytes. It is negative when the weights do not fit; keep the sign.
- max batch = usable bytes // KV bytes per sequence (rounded down), or 0 when usable bytes is 0 or less.

## Output format

Show the sizes along the way, then end your reply with `<answer>`, these six lines, then `</answer>`, each on a line of its own. Each value is a whole number of parameters, bytes or sequences in plain digits, with a minus sign when negative and no thousands separators:

```
<answer>
Parameters: <n>
Weight bytes: <n>
KV bytes per token: <n>
KV bytes per sequence: <n>
Usable bytes: <n>
Max batch: <n>
</answer>
```
