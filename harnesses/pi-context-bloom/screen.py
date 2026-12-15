"""Necessary literal trigrams for Python regex search over physical PDF pages."""

import re
from hashlib import blake2b
from re import _parser as rx

BITS = 8192


def grams(text):
    # Python IGNORECASE also matches these four characters to ASCII letters.
    folded = text.translate(str.maketrans("İıſK", "iisk")).lower()
    return {folded[i:i+3] for i in range(len(folded) - 2) if folded[i:i+3].isascii()}


def positions(key):
    digest = blake2b(key.encode(), digest_size=8).digest()
    return [int.from_bytes(digest[i:i+2], "little") % BITS for i in range(0, 8, 2)]


def build(texts, mode):
    if mode == "index":
        postings = {}
        for i, text in enumerate(texts):
            for key in grams(text):
                postings[key] = postings.get(key, 0) | 1 << i
        return postings
    if mode != "bloom":
        raise ValueError(mode)
    filters = []
    for text in texts:
        bits = bytearray(BITS // 8)
        for key in grams(text):
            for bit in positions(key):
                bits[bit // 8] |= 1 << (bit % 8)
        filters.append(bits)
    return filters


def candidates(search, index, count):
    """Intersect mandatory runs, union alternatives. Unconstrained branches admit every page."""
    universe = (1 << count) - 1

    def lookup(key):
        if isinstance(index, dict):
            return index.get(key, 0)
        probes = [(bit // 8, 1 << (bit % 8)) for bit in positions(key)]
        return sum(1 << i for i, bits in enumerate(index) if all(bits[j] & mask for j, mask in probes))

    def visit(nodes):
        possible = universe
        literal = ""
        for op, arg in nodes:
            if op == rx.LITERAL and arg < 128:
                literal += chr(arg)
                if len(literal) == 3:
                    possible &= lookup(literal.lower())
                    literal = literal[1:]
            else:
                literal = ""
                if op == rx.BRANCH:
                    alternatives = 0
                    for branch in arg[1]:
                        alternatives |= visit(branch)
                    possible &= alternatives
                elif op == rx.SUBPATTERN:
                    possible &= visit(arg[-1])
                elif op in (rx.MAX_REPEAT, rx.MIN_REPEAT, rx.POSSESSIVE_REPEAT) and arg[0]:
                    possible &= visit(arg[2])
            if not possible:
                break
        return possible

    mask = visit(rx.parse(search, re.I))
    return [i for i in range(count) if mask & (1 << i)]
