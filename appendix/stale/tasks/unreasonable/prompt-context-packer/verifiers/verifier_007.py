"""Verifier for prompt-context-packer case 007: the best selection of retrieved.json's examples for q01,
advanced, within 408 tokens at similarity 0.174 or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("007", "q01", "advanced", 408, 0.174)


def check(run):
    return check_packed(run, EXPECTED)
