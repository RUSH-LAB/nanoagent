"""Verifier for parcel-postage case 009: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py). Four boxes either
side of the oversized and too-large lines."""

from postage import answer, check_answer

ORIGIN = "02210"
# Each box as the forwarded message gives it: its number, ship-to ZIP, weight in pounds, then the three sides in inches
# (14 and a quarter is 14.25).
PARCELS = [
    ["1", "89109", "38", "40", "20", "14"],
    ["2", "89109", "38", "40", "20", "14.25"],
    ["3", "89109", "52", "46", "21", "21"],
    ["4", "89109", "52", "46", "21", "21.25"],
]
EXPECTED = answer("009", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
