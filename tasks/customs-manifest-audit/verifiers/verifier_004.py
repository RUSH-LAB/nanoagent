"""Use case 004 of customs-manifest-audit: a shipment's manifest, tariff schedule and trade measures."""

import customs

EXPECTED = customs.solve(customs.CASES / "files/004")


def check(run):
    return customs.check(run, EXPECTED)
