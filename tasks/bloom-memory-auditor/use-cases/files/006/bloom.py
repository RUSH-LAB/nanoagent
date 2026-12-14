"""Already-tried memory for the explorer: a Bloom filter over action keys like p07:a3 (page 7, action 3).

v2: 256 bits and 4 probes, all taken from one MD5 digest of the key. Saved little-endian, like the rest of our
binary formats.
"""

import hashlib
from pathlib import Path

BITS = 256
PROBES = 4


def probes(key):
    digest = hashlib.md5(key.encode("utf-8")).digest()
    return [int.from_bytes(digest[4 * i:4 * i + 4], "little") % BITS for i in range(PROBES)]


class Bloom:
    def __init__(self, bits=0):
        self.bits = bits

    def add(self, key):
        for bit in probes(key):
            self.bits |= 1 << bit

    def __contains__(self, key):
        return all(self.bits >> bit & 1 for bit in probes(key))

    def save(self, path):
        Path(path).write_bytes(self.bits.to_bytes(BITS // 8, "little"))

    @classmethod
    def load(cls, path):
        return cls(int.from_bytes(Path(path).read_bytes(), "little"))
