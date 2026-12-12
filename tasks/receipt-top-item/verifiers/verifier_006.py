"""Use case 006 of receipt-top-item: the item that cost the most on receipt 006 (receipts.py)."""

from top_item import check_item, expected

EXPECTED = expected("006")


def check(run):
    return check_item(run, EXPECTED)
