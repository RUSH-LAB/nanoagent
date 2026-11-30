---
name: plan-kv-cache
description: Computes a transformer model's parameter count, weight size, KV cache per token/sequence, and GPU batch capacity. Use for deployment planning when asked how many sequences fit.
---

# Plan kv cache

## Job

Work out six integer results for the deployment case: the model's total parameter count, its weights' size in bytes, the key/value cache size in bytes for one token, the key/value cache size in bytes for one sequence of the given context length, the GPU bytes left after reserving memory and loading the weights, and how many whole sequences' caches fit in that remaining space.

The case's data is in your message. Use your own shell or Python for arithmetic. Do every addition, multiplication, subtraction, and division with that tooling, not in your head, and copy exact values.

## Configuration values

From the supplied model configuration:

- `H` = hidden size
- `L` = number of layers
- `Q` = number of query heads
- `I` = intermediate size
- `V` = vocabulary size
- `K` = number of key/value heads; if the configuration does not give one, use `K = Q`
- `D` = head dimension; if the configuration does not give one, use `D = H / Q`
- `A` = attention-bias flag; false if the configuration does not set it
- `T` = tied-word-embeddings flag; false if the configuration does not set it
- Weight dtype from the configuration: float32, bfloat16, float16, or fp8

Ignore all other configuration entries.

## Parameter count

One layer consists of:

- Q projection: `H * Q * D`
- K and V projections: `2 * H * K * D`
- O projection: `Q * D * H`
- Gated MLP: `3 * H * I`
- Two layer norms: `2 * H`
- Attention-bias parameters, if `A` is true: `(Q + 2 * K) * D`

Total parameters:

`L * one_layer + H + V * H + V * H`

The final `+ V * H` is the language-model head. If `T` is true, omit that final `+ V * H` because the head is tied to the embeddings.

## Bytes per value

| dtype | bytes per value |
|---|---|
| float32 | 4 |
| bfloat16 | 2 |
| float16 | 2 |
| fp8 | 1 |

Weight size in bytes = total parameter count × bytes per value for the weight dtype.

For the KV cache, if the case gives a separate cache dtype, use that. If the cache dtype is given as automatic or none is given, use the same dtype as the weights.

## KV cache size

`cache_bytes_per_value = bytes per value for the KV cache dtype`

`KV bytes per token = 2 * L * K * D * cache_bytes_per_value`

The factor `2` accounts for one key and one value.

`KV bytes per sequence = KV bytes per token * context length`

Use the context length from the case, not any maximum-position embedding from the model configuration.

## Memory units

Convert memory quantities to bytes before subtracting:

- 1 GiB = 1024^3 bytes
- 1 GB = 1000^3 bytes
- 1 MiB = 1024^2 bytes
- 1 MB = 1000^2 bytes

`usable bytes = GPU memory bytes - reserved memory bytes - weight bytes`

This can be negative when the weights do not fit.

`maximum batch = floor(usable bytes / KV bytes per sequence)`

If usable bytes is zero or negative, the maximum batch is 0.

## Final values

Report six integers. Keep all byte counts exact. The only rounded-down value is the maximum batch.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "param_count": "<a whole number, not text: the model's parameters>",
  "weight_bytes": "<a whole number, not text: the weights' size>",
  "kv_bytes_per_token": "<a whole number, not text: the KV cache one token takes, keys and values over every layer>",
  "kv_bytes_per_sequence": "<a whole number, not text: the KV cache one sequence of context_length tokens takes>",
  "usable_bytes": "<a whole number, not text: GPU memory less reserved memory and the weights; negative when the weights do not fit>",
  "max_batch": "<a whole number, not text: how many whole sequences' KV caches fit in usable_bytes; 0 when usable_bytes is not positive>"
}
```

Its fields:

- `param_count` (whole number): The model's parameters
- `weight_bytes` (whole number): The weights' size
- `kv_bytes_per_token` (whole number): The KV cache one token takes, keys and values over every layer
- `kv_bytes_per_sequence` (whole number): The KV cache one sequence of context_length tokens takes
- `usable_bytes` (whole number): GPU memory less reserved memory and the weights; negative when the weights do not fit
- `max_batch` (whole number): How many whole sequences' KV caches fit in usable_bytes; 0 when usable_bytes is not positive
