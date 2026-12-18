"""The store's order records: `python orders.py lookup <order number>` shows one order, its dates, status, shipping
and items."""

import sys

from desk import load


def record(number, order):
    width = max(len(item["name"]) for item in order["items"]) + 2
    lines = [
        f"Order #{number}",
        f"Customer: {order['customer']}",
        f"Placed: {order['placed']}",
        f"Delivered: {order['delivered']}",
        f"Status: {order['status']}",
        f"Shipping paid: ${order['shipping']}",
        "Items:",
    ]
    lines += [f"  {item['quantity']} x {item['name']:<{width}}category: {item['category']:<20}${item['price']} each" for item in order["items"]]
    return "\n".join(lines)


def main(arguments):
    if len(arguments) != 2 or arguments[0] != "lookup":
        sys.exit("usage: python orders.py lookup <order number>")
    number = arguments[1].strip().lstrip("#")
    order = load()["orders"].get(number)
    print(record(number, order) if order else f"Order #{number} not found.")


if __name__ == "__main__":
    main(sys.argv[1:])
