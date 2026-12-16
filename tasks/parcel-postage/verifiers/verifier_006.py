"""Verifier for parcel-postage case 006: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py). Etsy orders from Portland, Maine, with tier and length boundaries."""

from postage import answer, check_answer, orders

ORIGIN = "04101"
# Each parcel as etsy_orders.csv gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = orders("006", "etsy_orders.csv")
EXPECTED = answer("006", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
