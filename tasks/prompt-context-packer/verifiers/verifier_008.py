"""Verifier for prompt-context-packer case 008: the best selection of retrieved.json's examples for q08,
intermediate, within 190 tokens at similarity 0.15 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("008", "q08", "intermediate", 190, 0.15)


def check(run):
    return check_packed(run, EXPECTED)
