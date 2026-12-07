"""Verifier for prompt-context-packer case 003: the best selection of retrieved.json's examples for q03,
intermediate, within 194 tokens at similarity 0.15 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("003", "q03", "intermediate", 194, 0.15)


def check(run):
    return check_packed(run, EXPECTED)
