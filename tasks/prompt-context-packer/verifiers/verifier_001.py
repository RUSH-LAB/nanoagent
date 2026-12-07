"""Verifier for prompt-context-packer case 001: the best selection of retrieved.json's examples for q07,
beginner, within 530 tokens at similarity 0.15 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("001", "q07", "beginner", 530, 0.15)


def check(run):
    return check_packed(run, EXPECTED)
