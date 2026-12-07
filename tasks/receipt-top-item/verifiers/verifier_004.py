"""Use case 004 of receipt-top-item: the item that cost the most on receipt 004 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("004")


def check(run):
    return check_item(run, EXPECTED)
