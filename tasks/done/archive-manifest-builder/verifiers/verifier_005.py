"""Use case 005 of archive-manifest-builder: the manifest of shopfront/ by its archive-rules."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("005", "shopfront")


def check(run):
    return check_manifest(run, EXPECTED)
