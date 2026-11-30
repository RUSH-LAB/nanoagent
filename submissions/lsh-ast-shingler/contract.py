from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    EXTRACT_SHINGLES = "extract_shingles"
    REFERENCE_SHINGLES = "reference_shingles"


class Task(Enum):
    COUNT_AST_SHINGLES = "count-ast-shingles"


@dataclass
class Shingle(Output):
    nodes: Annotated[list[str], "The k consecutive node type names that make up the shingle"]
    count: Annotated[int, "How many times the shingle occurs in the node type sequence"]


@dataclass
class ShingleInput(Output):
    source: Annotated[str, "A syntactically valid Python snippet"]
    k: Annotated[int, "Shingle length: how many consecutive node types make one shingle"]


@dataclass
class ShingleOutput(Output):
    node_types: Annotated[
        list[str], "The snippet's AST node type names in depth-first preorder, without Load, Store and Del contexts"
    ]
    shingles: Annotated[list[Shingle], "Each distinct k-shingle with its count, in order of first occurrence"]
    total: Annotated[int, "How many shingles the sequence has: len(node_types) - k + 1, or 0 if it is shorter than k"]
    distinct: Annotated[int, "How many different shingles there are"]


TOOLS = {
    Tool.EXTRACT_SHINGLES: (ShingleInput, ShingleOutput),
    Tool.REFERENCE_SHINGLES: (ShingleInput, ShingleOutput),
}
TASKS = {
    Task.COUNT_AST_SHINGLES: (ShingleInput, ShingleOutput),
}
