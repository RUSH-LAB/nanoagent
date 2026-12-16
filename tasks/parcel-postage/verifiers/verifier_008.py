"""Verifier for parcel-postage case 008: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py). An order-system
export whose parcels stop at different checks, in the skill's order."""

from postage import answer, check_answer, orders

ORIGIN = "55401"
# Each parcel as shipments_export.csv gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
COLUMNS = ("Order #", "Ship To Postal Code", "Weight (lb)", "Length", "Width", "Height")
PARCELS = orders("008", "shipments_export.csv", COLUMNS)
EXPECTED = answer("008", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
