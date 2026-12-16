"""Use case 010 of receipt-top-item: the item that cost the most on receipt 010 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("010")


def check(run):
    return check_item(run, EXPECTED)
