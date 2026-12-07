"""Use case 002 of archive-manifest-builder: the manifest of field-notes/ by its archive-rules."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("002", "field-notes")


def check(run):
    return check_manifest(run, EXPECTED)
