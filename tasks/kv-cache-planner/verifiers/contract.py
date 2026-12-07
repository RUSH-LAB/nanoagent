"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from typing import Annotated


CASE = "The case's number, 1 to 6"


@dataclass
class CaseOutput:
    case: Annotated[int, CASE]
    config_json: Annotated[str, "The model's config.json, as Hugging Face publishes it"]
    gpu_memory: Annotated[str, "The GPU's memory, a whole number and a unit: GiB, GB, MiB or MB, e.g. 80 GiB"]
    reserved_memory: Annotated[
        str, "Memory kept back from the model and its KV cache (CUDA context, activations), a whole number and a unit"
    ]
    context_length: Annotated[int, "How many tokens each sequence's KV cache must hold"]
    kv_cache_dtype: Annotated[str, "The KV cache's data type: auto (the weights' dtype), fp8, bfloat16 or float16"]
