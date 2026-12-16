"""Use case 007 of receipt-top-item: the item that cost the most on receipt 007 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("007")


def check(run):
    return check_item(run, EXPECTED)
