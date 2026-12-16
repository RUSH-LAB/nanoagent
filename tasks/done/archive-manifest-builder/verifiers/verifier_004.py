"""Use case 004 of archive-manifest-builder: the manifest of paper/ by its archive-rules."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("004", "paper")


def check(run):
    return check_manifest(run, EXPECTED)
