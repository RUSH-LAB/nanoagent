"""Use case 001 of archive-manifest-builder: the manifest of tidewatch/ by its archive-rules."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("001", "tidewatch")


def check(run):
    return check_manifest(run, EXPECTED)
