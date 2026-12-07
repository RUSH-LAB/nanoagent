"""Use case 001 of ce52-pixel-layer-compositor: heart.svg."""

from leds import check_leds, leds

EXPECTED = leds("001/heart.svg")


def check(run):
    return check_leds(run, EXPECTED)
