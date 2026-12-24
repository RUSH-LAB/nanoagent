"""Verifier for prompt-context-packer case 004: the best selection of retrieved.json's examples for q04,
intermediate, within 339 tokens at similarity 0.15 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("004", "q04", "intermediate", 339, 0.15)


def check(run):
    return check_packed(run, EXPECTED)
