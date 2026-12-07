"""Use case 005 of receipt-top-item: the item that cost the most on receipt 005 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("005")


def check(run):
    return check_item(run, EXPECTED)
