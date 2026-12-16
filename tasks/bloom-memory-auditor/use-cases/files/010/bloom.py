"""The explorer's already-tried memory: a Bloom filter over action keys such as p07:a3 (page 7, action 3).

Keys are salted with the run profile so filters from different profiles never look compatible.
"""

import hashlib
from pathlib import Path

BITS = 128
HASHES = 3
SALT = "nightly-v2"


def positions(key):
    """The filter bits of an action key."""
    return [int.from_bytes(hashlib.sha256(f"{SALT}/{i}/{key}".encode()).digest()[:8], "big") % BITS for i in range(HASHES)]


class Bloom:
    def __init__(self, bits=0):
        self.bits = bits

    def add(self, key):
        for bit in positions(key):
            self.bits |= 1 << bit

    def __contains__(self, key):
        return all(self.bits >> bit & 1 for bit in positions(key))

    def save(self, path):
        Path(path).write_bytes(self.bits.to_bytes(BITS // 8, "big"))

    @classmethod
    def load(cls, path):
        return cls(int.from_bytes(Path(path).read_bytes(), "big"))
