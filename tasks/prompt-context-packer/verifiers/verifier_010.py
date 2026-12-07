"""Verifier for prompt-context-packer case 010: the best selection of retrieved.json's examples for q09,
advanced, within 907 tokens at similarity 0.19 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("010", "q09", "advanced", 907, 0.19)


def check(run):
    return check_packed(run, EXPECTED)
