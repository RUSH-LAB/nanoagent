"""Verifier for parcel-postage case 010: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py). An eBay sales export, each
sale named by its sales record number."""

from postage import answer, check_answer, orders

ORIGIN = "33131"
# Each sale as ebay_sales_week48.csv gives it: sales record number, ship-to ZIP, weight in pounds, then the three sides
# in inches.
COLUMNS = ("Sales Record Number", "Ship To Zip", "Weight (lb)", "Length (in)", "Width (in)", "Height (in)")
PARCELS = orders("010", "ebay_sales_week48.csv", COLUMNS)
EXPECTED = answer("010", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
