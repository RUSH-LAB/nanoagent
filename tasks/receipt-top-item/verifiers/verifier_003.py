"""Use case 003 of receipt-top-item: the item that cost the most on receipt 003 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("003")


def check(run):
    return check_item(run, EXPECTED)
