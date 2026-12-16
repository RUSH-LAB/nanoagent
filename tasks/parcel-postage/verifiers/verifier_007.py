"""Verifier for parcel-postage case 007: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py). Two care
packages to military addresses, only the one under 1 pound taking the chart's under-1-pound exception."""

from postage import answer, check_answer

ORIGIN = "85016"
# Each parcel as the message gives it, named by its ship-to ZIP as the skill says for an unnamed parcel: name, ship-to
# ZIP, weight in pounds (12 ounces is 0.75 lb), then the three sides in inches.
PARCELS = [["09180", "09180", "3", "12", "10", "6"], ["96349", "96349", "0.75", "9", "6", "2"]]
EXPECTED = answer("007", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
