"""Use case 003 of customs-manifest-audit: a January 2025 import manifest audited under the HTSUS 2025 Basic Edition."""

import customs

EXPECTED = customs.audit(customs.CASES / "files/003/manifest.csv")


def check(run):
    return customs.check(run, EXPECTED)
