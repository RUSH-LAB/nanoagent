"""Use case 004 of ce52-pixel-layer-compositor: battery.svg."""

from leds import check_leds, leds

EXPECTED = leds("004/battery.svg")


def check(run):
    return check_leds(run, EXPECTED)
