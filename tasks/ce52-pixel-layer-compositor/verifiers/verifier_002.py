"""Use case 002 of ce52-pixel-layer-compositor: smiley.svg."""

from leds import check_leds, leds

EXPECTED = leds("002/smiley.svg")


def check(run):
    return check_leds(run, EXPECTED)
