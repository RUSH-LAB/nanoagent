"""MinHash over sets of shingles, shared by build_library.py and recall_server.py. Standard library only, since the
recall server runs on the task's Python inside the run's sandbox.
"""

import hashlib
import re

K = 128
PRIME = (1 << 61) - 1


def coefficients():
    """K fixed (a, b) pairs for the hash functions (a * x + b) mod PRIME, from SHA-256 of their index."""
    pairs = []
    for i in range(K):
        digest = hashlib.sha256(f"minhash-{i}".encode()).digest()
        pairs.append((int.from_bytes(digest[:8], "big") % (PRIME - 1) + 1, int.from_bytes(digest[8:16], "big") % PRIME))
    return pairs


COEFFICIENTS = coefficients()


def shingles(text, size):
    tokens = re.findall(r"\w+|[^\w\s]", text.lower())
    return {" ".join(tokens[i:i + size]) for i in range(max(1, len(tokens) - size + 1))}


def structure(code):
    """The code with its literals blanked (strings to S, numbers to N), so scripts that differ only in a case's data
    compare as the same."""
    code = re.sub(r"(\"\"\"|\'\'\'|\"|\')(?:\\.|(?!\1).)*?\1", " S ", code, flags=re.S)
    return re.sub(r"\b\d+(?:\.\d+)?\b", " N ", code)


def signature(items):
    """The MinHash signature of a set of strings: for each hash function, the least hash over the set."""
    values = [int.from_bytes(hashlib.blake2b(item.encode(), digest_size=8).digest(), "big") for item in items]
    return [min((a * v + b) % PRIME for v in values) for a, b in COEFFICIENTS]


def similarity(one, two):
    """The MinHash estimate of Jaccard similarity: the share of hash functions whose minima agree."""
    return sum(x == y for x, y in zip(one, two)) / K
