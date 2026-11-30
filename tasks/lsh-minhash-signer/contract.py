from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    COMPUTE_SIGNATURE = "compute_signature"


class Task(Enum):
    SIGN_SHINGLE_SET = "sign-shingle-set"


@dataclass
class SignatureInput(Output):
    shingles: Annotated[list[str], "The shingle strings of one document; repeats count once, as in a set"]
    num_hashes: Annotated[int, "m: how many hash functions to apply, and so the length of the signature"]
    seed: Annotated[int, "Selects the coefficients a_i and b_i of the hash functions"]


@dataclass
class SignatureOutput(Output):
    signature: Annotated[
        list[int], "For each hash function i, the minimum of h_i(x) over the shingles' integer codes x"
    ]
    prime: Annotated[int, "p, the modulus of every hash function"]
    distinct_shingles: Annotated[int, "How many different shingle strings were hashed"]


TOOLS = {
    Tool.COMPUTE_SIGNATURE: (SignatureInput, SignatureOutput),
}
TASKS = {
    Task.SIGN_SHINGLE_SET: (SignatureInput, SignatureOutput),
}
