"""The five receipts the photos show, as the till printed them: each item line's name, what it was rung up as (a single
price, a quantity at a unit price, or a weight at a price per pound) and any discount printed under it.

An item is (name, how, discount): how is ("each", cents), ("qty", count, cents) or ("lb", pounds, cents a pound);
discount is None or (label, cents). A taxable item's amount is followed by " T" on the receipt (its "taxable").
"""

from decimal import ROUND_HALF_UP, Decimal

TAX_RATE = Decimal("0.0825")

RECEIPTS = {
    # A weeknight shop: a pack of three cheap items beats the dearest single price.
    "001": {
        "header": ["CEDAR HILL MARKET", "2210 Oak Lawn Ave", "Dallas TX 75219", "(214) 555-0148"],
        "when": "03/14/2026 6:42 PM", "till": "Reg 04  Op 117  Trn 5583",
        "items": [
            ("WHOLE MILK GAL", ("each", 389), None),
            ("SOURDOUGH LOAF", ("each", 549), None),
            ("GREEK YOGURT 32OZ", ("qty", 3, 429), None),
            ("BANANAS", ("lb", "2.36", 59), None),
            ("CHEDDAR BLOCK 16OZ", ("each", 799), None),
            ("BABY SPINACH", ("each", 349), None),
            ("OLIVE OIL 1L", ("each", 1199), None),
            ("LARGE EGGS 18CT", ("each", 549), None),
        ],
        "taxable": set(),
        "tender": "VISA",
    },
    # A big weekend shop: the winner is a weighed item, and the dearest shelf price is a single bottle.
    "002": {
        "header": ["FAIRVIEW FOODS #31", "880 W Grand Ave", "Oakland CA 94612", "Store Mgr: D. Alvarez"],
        "when": "05/09/2026 11:18 AM", "till": "Lane 7  Cashier: MARISOL",
        "items": [
            ("ORG STRAWBERRIES", ("each", 499), None),
            ("AVOCADO HASS", ("qty", 4, 125), None),
            ("TORTILLAS CORN 30CT", ("each", 329), None),
            ("CHICKEN THIGHS BNLS", ("lb", "3.12", 449), None),
            ("JASMINE RICE 5LB", ("each", 899), None),
            ("BLACK BEANS 15OZ", ("qty", 6, 109), None),
            ("COTIJA CHEESE", ("each", 579), None),
            ("LIMES", ("qty", 8, 33), None),
            ("TRI TIP ROAST", ("lb", "2.47", 799), None),
            ("SPARKLING WATER 12PK", ("each", 599), None),
            ("PAPER TOWELS 6RL", ("each", 1149), None),
            ("DISH SOAP 28OZ", ("each", 399), None),
            ("COFFEE WHOLE BEAN", ("each", 1299), None),
            ("ROMAINE HEARTS 3PK", ("each", 399), None),
        ],
        "taxable": {"SPARKLING WATER 12PK", "PAPER TOWELS 6RL", "DISH SOAP 28OZ"},
        "tender": "DEBIT",
    },
    # A coupon under the biggest-looking line brings it below the next one.
    "003": {
        "header": ["NORTHGATE GROCERY", "415 Pine St", "Burlington VT 05401", "Thank you for shopping local"],
        "when": "02/21/2026 9:05 AM", "till": "Reg 2  Trn 20419",
        "items": [
            ("ROLLED OATS 42OZ", ("each", 549), None),
            ("COFFEE GROUND 24OZ", ("each", 1599), ("MFR COUPON", 400)),
            ("MAPLE SYRUP 16OZ", ("each", 1049), None),
            ("APPLES HONEYCRISP", ("lb", "3.40", 249), None),
            ("SALMON FILLET", ("lb", "1.18", 1199), None),
            ("BUTTER UNSALTED", ("qty", 2, 479), None),
            ("TOILET PAPER 12RL", ("each", 899), None),
        ],
        "taxable": {"TOILET PAPER 12RL"},
        "tender": "MASTERCARD",
    },
    # Two close totals, a store-card saving on another line, and the most items bought on a cheap line.
    "004": {
        "header": ["BRIGHTWAY MARKET", "61 Elm Street", "Columbus OH 43215", "www.brightway.example.com"],
        "when": "04/02/2026 7:51 PM", "till": "Reg 11  Op 42  Trn 9017",
        "items": [
            ("PASTA PENNE 16OZ", ("qty", 4, 149), None),
            ("MARINARA 24OZ", ("qty", 2, 449), None),
            ("PARMESAN WEDGE", ("each", 899), ("CARD SAVINGS", 150)),
            ("GROUND BEEF 85/15", ("lb", "2.04", 599), None),
            ("GARLIC BREAD", ("each", 399), None),
            ("CAESAR SALAD KIT", ("qty", 2, 499), None),
            ("RED WINE 750ML", ("each", 1199), None),
            ("ICE CREAM 1.5QT", ("each", 549), None),
            ("GARLIC", ("qty", 3, 69), None),
        ],
        "taxable": {"RED WINE 750ML"},
        "tender": "VISA",
    },
    # A warehouse-club run: instant savings under the two dearest items, both printed as a minus amount.
    "005": {
        "header": ["BULKWISE WAREHOUSE #412", "3300 Industrial Blvd", "Mesa AZ 85210", "Member 1112 0457 3390"],
        "when": "06/27/2026 2:34 PM", "till": "Whse 412  Trm 9  Trn 330  Op 81",
        "items": [
            ("PAPER TOWEL 12RL", ("each", 2399), ("INSTANT SAVINGS", 400)),
            ("WATER 40PK", ("each", 499), None),
            ("ROTISSERIE CHKN", ("each", 499), None),
            ("ATL SALMON", ("lb", "2.71", 999), None),
            ("COFFEE 3LB", ("each", 1999), ("INSTANT SAVINGS", 400)),
            ("ALMONDS 3LB", ("each", 1499), None),
            ("BERRIES MIX 4LB", ("each", 1299), None),
            ("EGGS 24CT", ("qty", 2, 699), None),
            ("LAUNDRY PODS 152", ("each", 2799), ("INSTANT SAVINGS", 900)),
            ("BAGELS 12CT", ("each", 699), None),
        ],
        "taxable": {"PAPER TOWEL 12RL", "WATER 40PK", "LAUNDRY PODS 152"},
        "tender": "VISA",
    },
}


def amount(how) -> Decimal:
    """The amount printed at the right of the item line, in dollars."""
    if how[0] == "each":
        return Decimal(how[1]) / 100
    if how[0] == "qty":
        return Decimal(how[1] * how[2]) / 100
    return (Decimal(how[1]) * how[2] / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def net(item) -> Decimal:
    """What the item cost: its printed amount less any discount printed under it."""
    name, how, discount = item
    return amount(how) - (Decimal(discount[1]) / 100 if discount else 0)


def totals(receipt) -> tuple[Decimal, Decimal, Decimal]:
    subtotal = sum((net(item) for item in receipt["items"]), Decimal("0.00"))
    taxable = sum((net(item) for item in receipt["items"] if item[0] in receipt["taxable"]), Decimal("0.00"))
    tax = (taxable * TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return subtotal, tax, subtotal + tax
