"""Verifier for parcel-postage case 003: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py)."""

from postage import answer, check_answer

ORIGIN = '98103'
# Each parcel as the orders.csv gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = [['S-301', '02139', '18', '22', '22', '21'], ['S-302', '78701', '9', '14.4', '14.4', '17.4'], ['S-303', '09012', '0.5', '9', '6', '1'], ['S-304', '55401', '1', '10', '8', '4'], ['S-305', '9810', '2', '10', '8', '4'], ['S-306', '30303', '70', '20', '16', '14']]
EXPECTED = answer("003", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
