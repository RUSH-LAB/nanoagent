"""Use case 009 of receipt-top-item: the item that cost the most on receipt 009 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("009")


def check(run):
    return check_item(run, EXPECTED)
