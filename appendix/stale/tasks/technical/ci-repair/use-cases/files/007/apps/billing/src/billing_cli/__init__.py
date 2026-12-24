def invoice_total(items):
    return sum(units * price for units, price in items)
