"""Verifier for parcel-postage case 004: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py)."""

from postage import answer, check_answer

ORIGIN = '60614'
# Each parcel as the message gives it, named by its ship-to ZIP as the skill says for an unnamed parcel: name, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = [['96201', '96201', '0.9', '9', '6', '3'], ['97205', '97205', '11', '10', '8', '26']]
EXPECTED = answer("004", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
