"""Verifier for parcel-postage case 001: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py)."""

from postage import answer, check_answer

ORIGIN = '77005'
# Each parcel as the orders.csv gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = [['1041', '10001', '12', '14', '10', '8'], ['1042', '09012', '0.75', '8', '6', '2'], ['1043', '94110', '3', '12', '12', '12'], ['1044', '33101', '8', '24', '10', '6'], ['1045', '98101', '20', '36', '20', '12'], ['1046', '60601', '72', '18', '12', '12'], ['1047', '85004', '6', '12.4', '12.4', '11.3']]
EXPECTED = answer("001", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
