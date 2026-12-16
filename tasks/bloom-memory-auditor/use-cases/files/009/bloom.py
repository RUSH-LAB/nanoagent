"""Tiny already-tried filter for the on-device explorer build (memory is tight there)."""

import hashlib
from pathlib import Path

M = 64  # bits
K = 2   # hash functions


def slots(key):
    return [int(hashlib.sha1(f"{key}#{i}".encode()).hexdigest(), 16) % M for i in range(K)]


class Bloom:
    def __init__(self, bits=0):
        self.bits = bits

    def add(self, key):
        for slot in slots(key):
            self.bits |= 1 << slot

    def __contains__(self, key):
        return all(self.bits >> slot & 1 for slot in slots(key))

    def save(self, path):
        Path(path).write_bytes(self.bits.to_bytes(M // 8, "big"))

    @classmethod
    def load(cls, path):
        return cls(int.from_bytes(Path(path).read_bytes(), "big"))
