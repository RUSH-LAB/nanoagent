"""Use case 001 of receipt-top-item: the item that cost the most on receipt 001 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("001")


def check(run):
    return check_item(run, EXPECTED)
