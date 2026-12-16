from decimal import Decimal


def parse_cents(amount):
    return int(Decimal(amount) * 100)
