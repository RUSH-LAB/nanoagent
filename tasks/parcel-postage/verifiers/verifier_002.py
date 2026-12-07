"""Verifier for parcel-postage case 002: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py)."""

from postage import answer, check_answer

ORIGIN = '30307'
# Each parcel as the message gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = [['A', '89109-1234', '25', '34', '22', '18'], ['B', '89109-1234', '31', '40', '30', '15'], ['C', '89109-1234', '33', '42', '30', '15']]
EXPECTED = answer("002", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
