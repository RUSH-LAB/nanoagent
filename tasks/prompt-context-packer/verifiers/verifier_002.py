"""Verifier for prompt-context-packer case 002: the best selection of retrieved.json's examples for q05,
advanced, within 784 tokens at similarity 0.15 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("002", "q05", "advanced", 784, 0.15)


def check(run):
    return check_packed(run, EXPECTED)
