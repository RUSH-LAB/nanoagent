"""Use case 010: the PC and server exports differ only in their line endings."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("010", "balance-transfer")


def check(run):
    return check_manifest(run, EXPECTED)
