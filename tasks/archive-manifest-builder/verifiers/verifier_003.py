"""Use case 003 of archive-manifest-builder: the manifest of soil-survey/ by its archive-rules."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("003", "soil-survey")


def check(run):
    return check_manifest(run, EXPECTED)
