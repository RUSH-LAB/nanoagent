"""Verifier for parcel-postage case 005: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py)."""

from postage import answer, check_answer

ORIGIN = '80205'
# Each parcel as the orders.csv gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = [['D-88', '21345', '3', '10', '8', '6'], ['D-89', '73301', '0', '10', '8', '6'], ['D-90', '46204', '12.1', '12', '10', '8'], ['D-91', '20001', '5', '31', '10', '10'], ['D-92', '84101', '10', '15.5', '15.5', '14.5']]
EXPECTED = answer("005", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
