"""Use case 001 of customs-manifest-audit: a January 2025 import manifest audited under the HTSUS 2025 Basic Edition."""

import customs

EXPECTED = customs.audit(customs.CASES / "files/001/manifest.csv")


def check(run):
    return customs.check(run, EXPECTED)
