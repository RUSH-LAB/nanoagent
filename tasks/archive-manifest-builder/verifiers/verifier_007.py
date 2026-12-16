"""Use case 007: the bracketed reel label is literal, not a character class."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("007", "tape-desk")


def check(run):
    return check_manifest(run, EXPECTED)
