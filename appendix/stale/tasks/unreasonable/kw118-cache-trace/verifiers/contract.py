"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class Policy(Enum):
    FIFO = "fifo"
    LRU = "lru"


@dataclass
class ComputeInput(Output):
    addresses: Annotated[list[int], "addresses"]
    sets: Annotated[int, "sets"]
    ways: Annotated[int, "ways"]
    block_size: Annotated[int, "block size"]
    policy: Annotated[Policy, "policy"]


@dataclass
class ComputeOutput(Output):
    hits: Annotated[list[bool], "hits"]
    evicted: Annotated[list[int], "evicted"]
    lines: Annotated[list[list[int]], "lines"]
    hit_count: Annotated[int, "hit count"]
    miss_count: Annotated[int, "miss count"]
