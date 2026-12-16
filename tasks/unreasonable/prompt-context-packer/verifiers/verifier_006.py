"""Verifier for prompt-context-packer case 006: the best selection of retrieved.json's examples for q02,
beginner, within 335 tokens at similarity 0.15 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("006", "q02", "beginner", 335, 0.15)


def check(run):
    return check_packed(run, EXPECTED)
