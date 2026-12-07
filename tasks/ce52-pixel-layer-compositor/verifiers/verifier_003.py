"""Use case 003 of ce52-pixel-layer-compositor: sunset.svg."""

from leds import check_leds, leds

EXPECTED = leds("003/sunset.svg")


def check(run):
    return check_leds(run, EXPECTED)
