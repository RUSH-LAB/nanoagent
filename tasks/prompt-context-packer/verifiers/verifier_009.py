"""Verifier for prompt-context-packer case 009: the best selection of retrieved.json's examples for q06,
intermediate, within 384 tokens at similarity 0.2 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("009", "q06", "intermediate", 384, 0.2)


def check(run):
    return check_packed(run, EXPECTED)
