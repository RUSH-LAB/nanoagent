"""Use case 008 of order-record-repair: the saved order files in use-cases/files/008/orders, repaired."""

from pathlib import Path

from orders import check_orders, expected_lines

ORDERS = Path(__file__).resolve().parent.parent / "use-cases/files/008/orders"
EXPECTED = expected_lines(ORDERS)


def check(run):
    return check_orders(run, EXPECTED)
