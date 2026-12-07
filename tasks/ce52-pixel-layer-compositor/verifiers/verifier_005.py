"""Use case 005 of ce52-pixel-layer-compositor: arrow.svg."""

from leds import check_leds, leds

EXPECTED = leds("005/arrow.svg")


def check(run):
    return check_leds(run, EXPECTED)
