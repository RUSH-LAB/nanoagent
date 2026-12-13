"""Use case 006: the library has no cleared transcripts to deposit."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("006", "handoff")


def check(run):
    return check_manifest(run, EXPECTED)
