import hashlib
from pathlib import Path

from contract import SignatureInput, SignatureOutput

PRIME = (1 << 61) - 1


def digest(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "big")


def encode(shingle: str) -> int:
    return digest(shingle) % PRIME


def coefficients(seed: int, index: int) -> tuple[int, int]:
    a = 1 + digest(f"a:{seed}:{index}") % (PRIME - 1)
    b = digest(f"b:{seed}:{index}") % PRIME
    return a, b


def compute_signature(given: SignatureInput, workspace: Path) -> SignatureOutput:
    if given.num_hashes < 1:
        raise ValueError("num_hashes must be at least 1")
    distinct = set(given.shingles)
    if not distinct:
        raise ValueError("shingles must not be empty")
    codes = [encode(shingle) for shingle in distinct]
    signature = []
    for index in range(given.num_hashes):
        a, b = coefficients(given.seed, index)
        signature.append(min((a * x + b) % PRIME for x in codes))
    return SignatureOutput(signature=signature, prime=PRIME, distinct_shingles=len(distinct))
