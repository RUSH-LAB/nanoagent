"""Use case 009: a recursive segment can cover zero, one, or several folders."""

from manifest import check as check_manifest
from manifest import expected

EXPECTED = expected("009", "wayfinding")


def check(run):
    return check_manifest(run, EXPECTED)
