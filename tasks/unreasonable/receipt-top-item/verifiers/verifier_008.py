"""Use case 008 of receipt-top-item: the item that cost the most on receipt 008 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("008")


def check(run):
    return check_item(run, EXPECTED)
