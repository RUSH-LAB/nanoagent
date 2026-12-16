"""Use case 008: count distinct paths, not distinct hashes or rule matches."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("008", "tour-pack")


def check(run):
    return check_manifest(run, EXPECTED)
