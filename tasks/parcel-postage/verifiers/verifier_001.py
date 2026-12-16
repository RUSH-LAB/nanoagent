"""Verifier for parcel-postage case 001: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py)."""

from postage import answer, check_answer, orders

ORIGIN = '77005'
# Each parcel as orders.csv gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = orders("001", "orders.csv")
EXPECTED = answer("001", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
