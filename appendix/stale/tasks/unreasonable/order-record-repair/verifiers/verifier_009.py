"""Use case 009 of order-record-repair: the saved order files in use-cases/files/009/orders, repaired."""

from pathlib import Path

from orders import check_orders, expected_lines

ORDERS = Path(__file__).resolve().parent.parent / "use-cases/files/009/orders"
EXPECTED = expected_lines(ORDERS)


def check(run):
    return check_orders(run, EXPECTED)
