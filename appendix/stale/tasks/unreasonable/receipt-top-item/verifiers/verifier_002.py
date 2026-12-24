"""Use case 002 of receipt-top-item: the item that cost the most on receipt 002 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("002")


def check(run):
    return check_item(run, EXPECTED)
