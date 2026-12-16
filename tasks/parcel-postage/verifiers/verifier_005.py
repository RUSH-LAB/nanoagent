"""Verifier for parcel-postage case 005: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py)."""

from postage import answer, check_answer, orders

ORIGIN = '80205'
# Each parcel as orders.csv gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = orders("005", "orders.csv")
EXPECTED = answer("005", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
