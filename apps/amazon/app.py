"""Amazon.com, through the tools of rigwild's Amazon MCP server and eleven of our own.

The first eight tools (connector.json) are all of those of https://github.com/rigwild/mcp-server-amazon at eb8ff666 (MIT,
see LICENSE), the most used shopping connector for Amazon that has a licence, copied as its locked MCP SDK 1.16.0 lists
them. Amazon has no connector for shoppers. No connector found has returns, wish lists or reviews to write, and this one
has no quantity, no choice at checkout and only pretends to buy, so the other eleven, from ``set-cart-quantity`` on, are
OURS, names and descriptions: no real connector's. What ``review-checkout`` and ``cancel-order`` take follows
github.com/reduck-ai/amazon-shopping-mcp (af9f26a, no licence: nothing copied). The first eight return the fields of the
real ones but images, and also what those leave out: in the history each item's quantity, price and status, of a product its
seller, stock, delivery and return policy. As in the real ones, their failures are ordinary results, not errors.

What Amazon does follows its own pages, read on 2026-12-25. Help pages are named by their id, as in
amazon.com/gp/help/customer/display.html?nodeId=<id>:

  * returns: 30 days from delivery for most items, 15 for Apple's, other windows for some, none for final sale, perishable
    or customized ones. Bought from November 1 to December 31, 2026: through January 31, 2027, Apple's through January 15.
    The refund comes after the item is received (GKM69DUUYKQWKWX7), to the payment method, the tax with it; a third-party
    seller's outbound shipping is not always refunded (GKQNFKFK5CF3C54B, G38BHJQ25PNCLUBU);
  * cancelling: single items or all, before the shipping process begins; for a third-party seller's own shipment within 30
    minutes, later the seller has to approve (GSL37WQTJZUYA9QE);
  * Prime: free One-Day, Two-Day or Standard Delivery (4-5 business days), as the item allows, counted in business days
    from when it ships (GRPQFCNVUDYCBG24). Without Prime: free from $35 of items shipped by Amazon, in 5 to 8 days
    (aboutamazon.com/news/retail/amazon-free-delivery; GZXW7X6AKTHNUP6H: sellers' own shipping fees apply even then);
  * sellers who ship themselves: a fee for each single item, 4-14 business days for standard (GFF7RJJ5K3KMFYU3);
  * tax: the combined state and local rate of the delivery address, by type of item, generally on shipping too (202036190);
  * reviews: only with $50 spent by card on Amazon.com in the past 12 months; stars from 1 to 5, text optional
    (GLHXEX85MENUE4XF, GL4WJF8BGV8VL6B8). They can be edited, and are checked against the guidelines. The star rating is
    a weighted model, not an average (aboutamazon.com/news/retail/amazon-customer-reviews-star-ratings).

Where Amazon documents nothing, the choice made here is this:

  * the holiday window is the same every year, though Amazon has published it only for each season;
  * a business day is Monday to Friday, holidays too; everything in stock ships today; the 5 to 8 days are business days;
  * Amazon does not publish what shipping costs without Prime below $35: the data says it (``standard_shipping``);
  * tax is rounded half up for each item and for each shipping charge; Amazon's is taxed if any item it ships is.
    Illinois' and Missouri's rule on where Amazon ships from is left out; tax and prices do not change after the order;
  * one checkout makes one order. Cancelled items leave its total, with their seller's shipping, and go back to stock;
    Amazon's own shipping charge stays while one item it ships does. An order of today is within the 30 minutes;
  * a return gives back price and tax, never shipping, and leaves the stock; return fees are not worked out. The item is
    to be sent back by the end of its return window. A replacement is a return and a new order;
  * the $50 are the totals of the orders of the last 365 days, today's and returned ones too, without cancelled items; the
    data must therefore hold them. A new review of the same
    product takes the place of the old one, and never changes the product's rating;
  * a search finds products with any of its words, those with most of them in the title first, then those with most of them
    anywhere, at most 48, about one page of results. A price in it ("under $50") is ignored, as the results show prices;
    nothing is sponsored. The history shows every order, newest first, not only the latest page;
  * a limit per customer counts for one order; fewer than 10 in stock are shown as "Only 3 left in stock";
  * all that Amazon ships of one order has one speed, that of its slowest item, so an item alone may come sooner. A delivery
    option chosen at review-checkout is forgotten when the cart changes so that it is no longer offered;
  * a delivery address is found by any words that only it has, abbreviated or not (Ave, Avenue; TX, Texas). The errors' words are our own.

Not here: Subscribe & Save, coupons and discounts for quantity, gift cards and gifts, adding addresses or cards, saving for
later, replacements and exchanges, same-day delivery, Alaska, Hawaii, Puerto Rico and other countries, product images.

The data file, all money in whole cents, dates as 2026-12-03 and none but ``arrives_by`` after the run's: ``user`` {name, email}; ``prime``
(true, false); ``standard_shipping``; ``addresses`` and ``cards``, the default first; ``products``; maybe ``cart``,
``checkout`` (the choices made at review-checkout), ``orders``, ``returns``, ``reviews``, ``my_reviews`` and ``wish_lists``.

  * An address has ``name``, ``line1``, ``city``, ``state`` (two letters), ``zip``, ``tax_rate`` in percent, maybe ``line2``. A card
    has ``brand``, ``last4`` and ``expires`` (2028-05).
  * A product has ``asin``, ``title``, ``price`` and ``stock``; maybe ``list_price``, ``brand``, ``category``, ``features`` (a list),
    ``description``, ``rating`` with ``rating_count``, ``limit`` (per customer), ``return_days`` (0: not returnable), ``taxable`` (true
    unless given), ``seller`` (Amazon.com unless given), and one of ``prime_days`` (1, 2 or 5: how fast Prime brings it; 2
    unless given) for what Amazon ships, or ``shipping`` {price for each unit, days: [4, 14]} for what the seller ships.
  * A cart item has ``asin`` and ``quantity``, a wish list ``name`` and ``asins``.
  * An order has ``number``, ``placed_on``, ``address`` (as above, without the rate), ``payment`` ("Visa ending in 4242"), ``items``, and
    maybe Amazon's ``shipping`` and ``shipping_tax``. An item has ``asin``, ``quantity``, ``price`` each, ``tax`` on all of them, ``status``
    (ordered, preparing, shipped, delivered, cancelled), ``delivered_on`` once delivered, ``arrives_by`` before; maybe the
    seller's ``shipping`` and ``shipping_tax``, and ``cancellation_requested``. Of two orders of one day the later in the list is
    the newer.
  * A return has ``id``, ``order``, ``asin``, ``quantity``, ``reason``, ``requested_on``, maybe ``comments`` and, once paid, ``refunded_on``.
  * A review has ``asin``, ``author``, ``rating``, ``date``, ``verified``, maybe ``title``, ``text`` and ``helpful`` (votes). The user's own are in
    ``my_reviews``, without author, verified and votes.
"""

import json
import re
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from apps import App, ToolError, hits, problem, terms, words

FREE_FROM = 35_00
REVIEWS_FROM = 50_00
PAGE = 48
SPEEDS = {"one-day": ("One-Day Delivery", 1, 1), "two-day": ("Two-Day Delivery", 2, 2), "standard": ("Standard Delivery", 4, 5)}
WITHOUT_PRIME = ("Standard Shipping", 5, 8)
STATES = dict(pair.split("=") for pair in (
    "AL=Alabama,AZ=Arizona,AR=Arkansas,CA=California,CO=Colorado,CT=Connecticut,DE=Delaware,DC=District of Columbia,FL=Florida,GA=Georgia,ID=Idaho,IL=Illinois,IN=Indiana,"
    "IA=Iowa,KS=Kansas,KY=Kentucky,LA=Louisiana,ME=Maine,MD=Maryland,MA=Massachusetts,MI=Michigan,MN=Minnesota,MS=Mississippi,MO=Missouri,MT=Montana,NE=Nebraska,NV=Nevada,"
    "NH=New Hampshire,NJ=New Jersey,NM=New Mexico,NY=New York,NC=North Carolina,ND=North Dakota,OH=Ohio,OK=Oklahoma,OR=Oregon,PA=Pennsylvania,RI=Rhode Island,SC=South Carolina,"
    "SD=South Dakota,TN=Tennessee,TX=Texas,UT=Utah,VT=Vermont,VA=Virginia,WA=Washington,WV=West Virginia,WI=Wisconsin,WY=Wyoming"
).split(","))
# What an address writes in more than one way.
SAME = [set(each.split()) for each in (
    "avenue ave av", "street st saint", "road rd", "drive dr", "lane ln", "boulevard blvd", "court ct", "place pl", "parkway pkwy", "highway hwy", "circle cir", "terrace ter", "square sq",
    "suite ste", "apartment apt", "building bldg", "floor fl", "north n", "south s", "east e", "west w", "northeast ne", "northwest nw", "southeast se", "southwest sw",
)]
# A price in a search: "$40", "under 50 dollars", "$40-$60", "between 40 and 60 dollars", and at its end "under 50".
NUMBER, TO = r"(?<![\w.,])[0-9][0-9,]*(?:\.[0-9]+)?", r" ?(?:-|–|to|and) ?"
BELOW = r"\b(?:under|below|less than|cheaper than|up to|at most|max|maximum|between) "
BOUND = rf"(?:{BELOW}|\b(?:over|above|more than|at least|around|about|from) )"
MONEY = rf"(?:\$ ?{NUMBER}|{NUMBER} ?(?:dollars?|bucks|usd)\b)"
PRICE = re.compile(rf"(?:{BOUND})?(?:(?:\$ ?)?{NUMBER}{TO})?{MONEY}(?:{TO}{NUMBER}(?! ?[^\W\d]))?|{BELOW}{NUMBER}(?:{TO}{NUMBER})?$", re.IGNORECASE)
SMALL_WORDS = set("a an and at by for from in of on or the to with".split())

TEXT, FLAG = {"type": "string", "pattern": r"\S"}, {"type": "boolean"}
CENTS, COUNT = {"type": "integer", "minimum": 0}, {"type": "integer", "minimum": 1}
ASIN, DAY = {"type": "string", "pattern": "^[A-Z0-9]{10}$"}, {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
STARS = {"type": "integer", "minimum": 1, "maximum": 5}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict, least: int = 0) -> dict:
    return {"type": "array", "items": shape(needed, maybe), "minItems": least}


ADDRESS = {"name": TEXT, "line1": TEXT, "city": TEXT, "state": {"enum": list(STATES)}, "zip": {"type": "string", "pattern": "^[0-9]{5}(-[0-9]{4})?$"}}
STATUSES = ["ordered", "preparing", "shipped", "delivered", "cancelled"]
DATA = shape(
    {
        "user": shape({"name": TEXT, "email": TEXT}, {}),
        "prime": FLAG,
        "standard_shipping": CENTS,
        "addresses": rows(ADDRESS | {"tax_rate": {"type": "number", "minimum": 0, "maximum": 20}}, {"line2": TEXT}, least=1),
        "cards": rows({"brand": TEXT, "last4": {"type": "string", "pattern": "^[0-9]{4}$"}, "expires": {"type": "string", "pattern": "^[0-9]{4}-(0[1-9]|1[0-2])$"}}, {}, least=1),
        "products": rows(
            {"asin": ASIN, "title": TEXT, "price": CENTS | {"minimum": 1}, "stock": CENTS},
            {
                "list_price": CENTS, "brand": TEXT, "category": TEXT, "features": {"type": "array", "items": TEXT}, "description": TEXT,
                "rating": {"type": "number", "minimum": 1, "maximum": 5}, "rating_count": COUNT, "limit": COUNT, "return_days": {"type": "integer", "minimum": 0, "maximum": 365},
                "taxable": FLAG, "seller": TEXT, "prime_days": {"type": "integer", "enum": [1, 2, 5]},
                "shipping": shape({"price": CENTS, "days": {"type": "array", "items": COUNT | {"maximum": 60}, "minItems": 2, "maxItems": 2}}, {}),
            },
        ),
    },
    {
        "cart": rows({"asin": ASIN, "quantity": COUNT}, {}),
        "checkout": shape({}, {"address": CENTS, "card": CENTS, "delivery": {"enum": list(SPEEDS)}}),
        "orders": rows(
            {
                "number": {"type": "string", "pattern": "^[0-9]{3}-[0-9]{7}-[0-9]{7}$"}, "placed_on": DAY, "address": shape(ADDRESS, {"line2": TEXT}), "payment": {"type": "string", "pattern": " ending in [0-9]{4}$"},
                "items": rows(
                    {"asin": ASIN, "quantity": COUNT, "price": COUNT, "tax": CENTS, "status": {"enum": STATUSES}},
                    {"arrives_by": DAY, "delivered_on": DAY, "shipping": CENTS, "shipping_tax": CENTS, "cancellation_requested": {"const": True}}, least=1,
                ),
            },
            {"shipping": CENTS, "shipping_tax": CENTS},
        ),
        "returns": rows({"id": COUNT, "order": TEXT, "asin": ASIN, "quantity": COUNT, "reason": TEXT, "requested_on": DAY}, {"comments": TEXT, "refunded_on": DAY}),
        "reviews": rows({"asin": ASIN, "author": TEXT, "rating": STARS, "date": DAY, "verified": FLAG}, {"title": TEXT, "text": TEXT, "helpful": CENTS}),
        "my_reviews": rows({"asin": ASIN, "rating": STARS, "date": DAY}, {"title": TEXT, "text": TEXT}),
        "wish_lists": rows({"name": TEXT, "asins": {"type": "array", "items": ASIN}}, {}),
    },
)


def money(cents: int) -> str:
    return f"${cents // 100:,}.{cents % 100:02}"


def percent(cents: int, rate: float) -> int:
    return int((cents * Decimal(str(rate)) / 100).quantize(Decimal(1), ROUND_HALF_UP))


def written(day: str | date) -> str:
    day = date.fromisoformat(day) if isinstance(day, str) else day
    return f"{day:%A, %B} {day.day}, {day.year}"


def shown(value: list | dict) -> str:
    """As the connector writes its results."""
    return json.dumps(value, indent=2, ensure_ascii=False)


def clean(text: str | None) -> str:
    """The text without the blanks around it; empty when nothing in it can be seen."""
    return text.strip() if text and any(letter.isprintable() and not letter.isspace() for letter in text) else ""


def link(asin: str) -> str:
    return f"https://www.amazon.com/dp/{asin}"


def business_day(start: date, count: int) -> date:
    """The ``count``-th business day after ``start``."""
    while count:
        start += timedelta(1)
        count -= start.weekday() < 5
    return start


def place(address: dict) -> str:
    return ", ".join([address["name"], address["line1"], *([address["line2"]] if "line2" in address else []), f"{address['city']}, {address['state']} {address['zip']}"])


def spellings(address: dict) -> list[set[str]]:
    """Each word of an address, in all the ways it may be written; the state is one word."""
    street = words(" ".join(value for field, value in address.items() if field not in ("state", "tax_rate")))
    return [{word}.union(*(same for same in SAME if word in same)) for word in street] + [{address["state"].lower(), *words(STATES[address["state"]])}]


def by_amazon(product: dict) -> bool:
    return "shipping" not in product


def alive(order: dict) -> list[dict]:
    return [item for item in order["items"] if item["status"] != "cancelled"]


def share(item: dict, count: int) -> int:
    """The tax on the first ``count`` of an order's item, so that all parts make the whole."""
    return (2 * item["tax"] * count + item["quantity"]) // (2 * item["quantity"])


class Amazon(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.products = self.by("products", "asin")
        self.orders = self.by("orders", "number")
        self.cart = self.by("cart", "asin")
        self.mine = self.by("my_reviews", "asin")
        self.by("returns", "id")
        self.by("cards", "last4")
        for name in ("cart", "reviews", "my_reviews"):
            for row in self.state.get(name, []):
                self.must(row["asin"] in self.products, f"{name}: no product {row['asin']}")
        for name in ("reviews", "my_reviews"):
            for row in self.state.get(name, []):
                self.dates(f"{name} of {row['asin']}", row["date"])
        for product in self.products.values():
            self.check_product(product)
        for item in self.cart.values():
            product = self.products[item["asin"]]
            self.must(item["quantity"] <= self.most(product), f"cart: {item['quantity']} of {item['asin']}, more than can be bought")
        chosen = self.state.get("checkout", {})
        self.must(chosen.get("address", 0) < len(self.state["addresses"]) and chosen.get("card", 0) < len(self.state["cards"]), "checkout: no such address or card")
        self.must(chosen.get("delivery", "") in {"", *self.options()}, "checkout: this cart has no such delivery option")
        places = [frozenset(words(place(address))) for address in self.state["addresses"]]
        self.must(len(set(places)) == len(places), "addresses: two are the same")
        for order in self.orders.values():
            self.check_order(order)
        for row in self.state.get("returns", []):
            self.check_return(row)
        for order, item in ((order, item) for order in self.orders.values() for item in order["items"]):
            self.must(self.returned(order, item) <= item["quantity"], f"returns: more of {item['asin']} than were bought")
        lists = self.state.get("wish_lists", [])
        self.must(len({" ".join(words(each["name"])) or each["name"] for each in lists}) == len(lists), "wish_lists: two have the same name")
        for each in lists:
            self.must(len(set(each["asins"])) == len(each["asins"]) and set(each["asins"]) <= set(self.products), f"wish_lists: {each['name']}: a product is there twice or not in products")

    @staticmethod
    def must(holds: bool, otherwise: str) -> None:
        if not holds:
            raise ValueError(otherwise)

    def by(self, name: str, key: str) -> dict[str, dict]:
        found = {row[key]: row for row in self.state.get(name, [])}
        self.must(len(found) == len(self.state.get(name, [])), f"{name}: two have the same {key}")
        return found

    def dates(self, where: str, *days: str) -> None:
        """A ValueError unless the days are real, in this order, and none is after the run's."""
        try:
            read = [date.fromisoformat(day) for day in days]
        except ValueError as error:
            raise ValueError(f"{where}: {error}") from error
        self.must(read == sorted(read) and read[-1] <= self.today, f"{where}: {' and '.join(days)} are out of order or after the run's date")

    def check_product(self, product: dict) -> None:
        where = f"products: {product['asin']}"
        self.must(("rating" in product) == ("rating_count" in product), f"{where}: rating and rating_count go together")
        self.must(sum(row["asin"] == product["asin"] for row in self.state.get("reviews", [])) <= product.get("rating_count", 0), f"{where}: more reviews than rating_count")
        self.must(product.get("list_price", product["price"]) >= product["price"], f"{where}: list_price is below price")
        if not by_amazon(product):
            self.must("prime_days" not in product and "seller" in product, f"{where}: with shipping, it needs a seller and has no prime_days")
            self.must(product["shipping"]["days"] == sorted(product["shipping"]["days"]), f"{where}: shipping days are out of order")

    def check_order(self, order: dict) -> None:
        self.must(len({item["asin"] for item in order["items"]}) == len(order["items"]), f"orders: {order['number']}: one product is there twice")
        self.dates(f"orders: {order['number']}", order["placed_on"])
        for item in order["items"]:
            where = f"orders: {order['number']}: {item['asin']}"
            self.must(item["asin"] in self.products, f"{where}: not in products")
            status, seller_ships = item["status"], not by_amazon(self.products[item["asin"]])
            self.must(("delivered_on" in item) == (status == "delivered") and ("arrives_by" in item) == (status in STATUSES[:3]), f"{where}: delivered_on goes with delivered, arrives_by with ordered, preparing and shipped")
            if "delivered_on" in item:
                self.dates(where, order["placed_on"], item["delivered_on"])
            if "arrives_by" in item:
                self.must(order["placed_on"] <= date.fromisoformat(item["arrives_by"]).isoformat(), f"{where}: arrives before it was ordered")
            self.must(seller_ships or not {"shipping", "shipping_tax", "cancellation_requested"} & set(item), f"{where}: Amazon ships it, so its shipping is the order's, and no seller approves")
            self.must(item["quantity"] <= self.products[item["asin"]].get("limit", item["quantity"]), f"{where}: more than the limit per customer")
            untaxed = not self.products[item["asin"]].get("taxable", True)
            for tax, on in ((item["tax"], item["price"] * item["quantity"]), (item.get("shipping_tax", 0), item.get("shipping", 0))):
                self.must(tax <= (0 if untaxed else on), f"{where}: tax above what it is on, or on a product that is not taxed")
            self.must("cancellation_requested" not in item or status in STATUSES[:2], f"{where}: cancellation_requested, but {status}")

        amazons = [product for item in order["items"] if by_amazon(product := self.products[item["asin"]])]
        self.must(bool(amazons) or not order.get("shipping", 0), f"orders: {order['number']}: shipping, but Amazon ships none of it")
        taxed = any(product.get("taxable", True) for product in amazons)
        self.must(order.get("shipping_tax", 0) <= (order.get("shipping", 0) if taxed else 0), f"orders: {order['number']}: shipping_tax above shipping, or with nothing taxed")

    def check_return(self, row: dict) -> None:
        where = f"returns: {row['id']}"
        item = next((item for item in self.orders.get(row["order"], {"items": []})["items"] if item["asin"] == row["asin"]), None)
        self.must(item is not None and item["status"] == "delivered", f"{where}: its order has no such delivered item")
        self.dates(where, item["delivered_on"], row["requested_on"], *([row["refunded_on"]] if "refunded_on" in row else []))
        last = self.return_by(self.orders[row["order"]], item)
        self.must(last is not None and row["requested_on"] <= last.isoformat(), f"{where}: requested after the return window, or not returnable")

    # What is derived from the state.

    def product(self, asin: str) -> dict:
        if (found := self.products.get(asin.strip().upper())) is None:
            raise ToolError(f"There is no product with the ASIN {asin}. search-products gives the ASINs")
        return found

    def order(self, number: str) -> dict:
        if (found := self.orders.get(number.strip())) is None:
            raise ToolError(f"There is no order {number}. get-orders-history gives the order numbers")
        return found

    def most(self, product: dict) -> int:
        """How many can be bought at once."""
        return min(product["stock"], product.get("limit", product["stock"]))

    def enough(self, product: dict, quantity: int) -> None:
        if quantity > self.most(product):
            limited = product.get("limit", product["stock"]) < product["stock"]
            raise ToolError(f"{product['title']} is out of stock" if not product["stock"] else f"Only {self.most(product)} of {product['title']} can be bought: {'the limit per customer' if limited else 'no more are in stock'}")

    def returned(self, order: dict, item: dict, before: int | None = None) -> int:
        """How many of an order's item were sent back, or are to be; only in the returns made before the one of id ``before``."""
        count = 0
        for row in self.state.get("returns", []):
            if row["id"] == before:
                break
            if (row["order"], row["asin"]) == (order["number"], item["asin"]):
                count += row["quantity"]
        return count

    def return_days(self, product: dict) -> int:
        return product.get("return_days", 15 if self.apple(product) else 30)

    @staticmethod
    def apple(product: dict) -> bool:
        return words(product.get("brand", "")) == ["apple"]

    def return_by(self, order: dict, item: dict) -> date | None:
        """The last day to return a delivered item; None when it cannot be returned."""
        product, placed = self.products[item["asin"]], date.fromisoformat(order["placed_on"])
        if not (days := self.return_days(product)):
            return None
        last = date.fromisoformat(item["delivered_on"]) + timedelta(days)
        return max(last, self.holiday(product, placed)) if placed.month > 10 else last

    def holiday(self, product: dict, placed: date) -> date:
        return date(placed.year + 1, 1, 15 if self.apple(product) else 31)

    def refund(self, row: dict) -> int:
        order = self.orders[row["order"]]
        item = next(item for item in order["items"] if item["asin"] == row["asin"])
        before = self.returned(order, item, row["id"])
        return item["price"] * row["quantity"] + share(item, before + row["quantity"]) - share(item, before)

    def bill(self, order: dict) -> dict[str, int]:
        """What the order costs, without its cancelled items."""
        items = alive(order)
        amazons = any(by_amazon(self.products[item["asin"]]) for item in items)
        subtotal = sum(item["price"] * item["quantity"] for item in items)
        shipping = sum(item.get("shipping", 0) for item in items) + amazons * order.get("shipping", 0)
        tax = sum(item["tax"] + item.get("shipping_tax", 0) for item in items) + amazons * order.get("shipping_tax", 0)
        return {"itemsSubtotal": subtotal, "shipping": shipping, "tax": tax, "total": subtotal + shipping + tax}

    def said_status(self, item: dict) -> str:
        if item["status"] == "delivered":
            return f"Delivered {written(item['delivered_on'])}"
        if item["status"] == "cancelled":
            return "Cancelled"
        said = f"{ {'ordered': 'Not yet shipped', 'preparing': 'Preparing for shipment', 'shipped': 'Shipped'}[item['status']]}, arriving by {written(item['arrives_by'])}"
        return said + ("; cancellation requested, the seller has to approve it" if "cancellation_requested" in item else "")

    def said_stock(self, product: dict) -> str:
        return "Currently unavailable" if not product["stock"] else "In Stock" if product["stock"] > 9 else f"Only {product['stock']} left in stock"

    def said_delivery(self, product: dict) -> str:
        if not product["stock"]:
            return self.said_stock(product)
        if not by_amazon(product):
            first, last = (written(business_day(self.today, days)) for days in product["shipping"]["days"])
            price = product["shipping"]["price"]
            return f"{f'{money(price)} shipping for each unit' if price else 'FREE delivery'}, shipped by the seller, arrives {first} to {last}"
        if self.state["prime"]:
            _, _, days = next(speed for speed in SPEEDS.values() if speed[2] >= product.get("prime_days", 2))
            return f"FREE Prime delivery by {written(business_day(self.today, days))}"
        return f"FREE delivery by {written(business_day(self.today, WITHOUT_PRIME[2]))} with {money(FREE_FROM)} or more of items shipped by Amazon, otherwise {money(self.state['standard_shipping'])} for the order"

    def said_returns(self, product: dict) -> str:
        if not (days := self.return_days(product)):
            return "Not returnable"
        extended = f"; ordered today, at least through {written(self.holiday(product, self.today))}" if self.today.month > 10 else ""
        return f"Returnable within {days} days of delivery{extended}"

    def seller(self, product: dict) -> dict:
        return {"soldBy": product.get("seller", "Amazon.com"), "shippedBy": "Amazon" if by_amazon(product) else product["seller"]}

    def rated(self, product: dict, count: str) -> dict:
        return {"averageRating": str(product["rating"]), count: str(product["rating_count"])} if "rating" in product else {}

    # The connector's own tools.

    def search_products(self, searchTerm: str) -> str:
        unpriced = PRICE.sub(" ", " ".join(searchTerm.split()))
        asked = list(dict.fromkeys(terms(unpriced)))
        asked = " ".join([term for term in asked if term.casefold() not in SMALL_WORDS] or asked)
        exact, ranked = self.products.get(searchTerm.strip().upper()), []
        for product in [exact] if exact else self.products.values():
            found = hits(asked, product["title"], product.get("brand", ""), product.get("category", ""), product.get("description", ""), *product.get("features", []))
            if exact or found:
                ranked.append(((hits(asked, product["title"]), found), product))
        ranked.sort(key=lambda pair: pair[0], reverse=True)
        if not ranked:
            return f'No products found for search term "{searchTerm}".' + ("" if asked else " Name a product: a search is by words, and does not look at prices.")
        return shown([
            {"asin": product["asin"], "title": product["title"], "isSponsored": False}
            | ({"brand": product["brand"]} if "brand" in product else {})
            | {"price": money(product["price"]), "reviews": self.rated(product, "reviewCount"), "isPrimeEligible": by_amazon(product), "availability": self.said_stock(product),
               "deliveryInfo": self.said_delivery(product), "productUrl": link(product["asin"])}
            for _, product in ranked[:PAGE]
        ])

    def get_product_details(self, asin: str) -> str:
        try:
            product = self.product(asin)
        except ToolError as error:
            raise ToolError(f"An error occurred while retrieving product details. Error: {error}", flagged=False) from error
        about = {"overview": product.get("description"), "features": "\n".join(product.get("features", [])) or None}
        limit = {"limitPerCustomer": product["limit"]} if "limit" in product else {}
        return shown(
            {"asin": product["asin"], "title": product["title"], "price": money(product["price"])}
            | ({"listPrice": money(product["list_price"])} if "list_price" in product else {})
            | {field: product[field] for field in ("brand", "category") if field in product}
            | {"canUseSubscribeAndSave": False, "description": {name: text for name, text in about.items() if text}, "reviews": self.rated(product, "reviewsCount"), "availability": self.said_stock(product)}
            | limit | self.seller(product)
            | {"isPrimeEligible": by_amazon(product), "deliveryInfo": self.said_delivery(product), "returnPolicy": self.said_returns(product), "productUrl": link(product["asin"])}
        )

    def get_cart_content(self) -> str:
        if not self.cart:
            return "Your Amazon cart is empty."
        items = [{
            "title": self.products[asin]["title"], "price": money(self.products[asin]["price"]), "quantity": item["quantity"], "productUrl": link(asin), "asin": asin,
            "availability": self.said_stock(self.products[asin]), "isSelected": True,
        } for asin, item in self.cart.items()]
        return shown({"isEmpty": False, "items": items, "subtotal": money(self.subtotal(self.cart.values())), "totalItems": sum(item["quantity"] for item in self.cart.values())})

    def subtotal(self, items) -> int:
        return sum(self.products[item["asin"]]["price"] * item["quantity"] for item in items)

    def add_to_cart(self, asin: str) -> str:
        try:
            product = self.product(asin)
            item = self.cart.get(product["asin"], {"asin": product["asin"], "quantity": 0})
            self.enough(product, item["quantity"] + 1)
        except ToolError as error:
            raise ToolError(f"❌ Failed to add product to cart: {error}", flagged=False) from error
        item["quantity"] += 1
        if product["asin"] not in self.cart:
            self.state.setdefault("cart", []).append(item)
        return f"✅ Product {product['asin']} successfully added to cart (quantity in the cart: {item['quantity']})" + self.settle()

    def remove_from_cart(self, asin: str) -> str:
        if (item := self.cart.get(asin.strip().upper())) is None:
            raise ToolError(f"❌ Item with ASIN {asin} was not found in the active cart. Nothing removed.", flagged=False)
        self.state["cart"].remove(item)
        return f"✅ Successfully removed item {item['asin']} from cart." + self.settle()

    def clear_cart(self) -> str:
        if not self.cart:
            return "No items found in cart to remove"
        self.state["cart"] = []
        return f"Successfully cleared cart. Removed {len(self.cart)} items." + self.settle()

    def settle(self) -> str:
        """Forgets the delivery option chosen at review-checkout when the changed cart no longer has it, and says so."""
        chosen = self.state.get("checkout", {})
        if chosen.get("delivery", "") in {"", *self.options()}:
            return ""
        del chosen["delivery"]
        return " The delivery option chosen before is not offered for this cart and was dropped; review-checkout shows the options."

    def get_orders_history(self) -> str:
        orders = sorted(reversed(self.state.get("orders", [])), key=lambda order: order["placed_on"], reverse=True)
        return shown([self.summary(order) for order in orders]) if orders else "No orders found."

    def summary(self, order: dict) -> dict:
        statuses = list(dict.fromkeys(map(self.said_status, order["items"])))
        address = order["address"]
        return {
            "orderInfo": {
                "orderNumber": order["number"], "orderDate": written(order["placed_on"]), "total": money(self.bill(order)["total"]),
                "deliveryAddress": {"name": address["name"], "address": place(address).removeprefix(f"{address['name']}, "), "country": "United States"},
                "status": " / ".join(statuses), "collectionDate": None,
            },
            "items": [self.bought(order, item) for item in order["items"]],
            "returns": [self.said_return(row) for row in self.state.get("returns", []) if row["order"] == order["number"]],
        }

    def bought(self, order: dict, item: dict) -> dict:
        last = self.return_by(order, item) if item["status"] == "delivered" else None
        eligible = last is not None and self.today <= last and self.returned(order, item) < item["quantity"]
        return {
            "title": self.products[item["asin"]]["title"], "productUrl": link(item["asin"]), "asin": item["asin"], "quantity": item["quantity"], "priceEach": money(item["price"]),
            "status": self.said_status(item), "returnEligible": eligible, "returnDate": written(last) if eligible else None,
        }

    def perform_purchase(self) -> str:
        try:
            quote = self.quote(self.state.get("checkout", {}))
        except ToolError as error:
            raise ToolError(f"❌ Nothing was ordered: {error}", flagged=False) from error
        while (number := f"114-{(new := self.new_number()) * 7_368_787 % 10**7:07}-{new * 3_141_593 % 10**7:07}") in self.orders:
            pass
        order = {"number": number, "placed_on": self.today.isoformat(), "address": {field: value for field, value in quote["address"].items() if field != "tax_rate"}, "payment": self.said_card(quote["card"])}
        order |= {"items": quote["items"], "shipping": quote["shipping"], "shipping_tax": quote["shipping_tax"]}
        for item in quote["items"]:
            self.products[item["asin"]]["stock"] -= item["quantity"]
        self.state.setdefault("orders", []).append(order)
        self.state["cart"] = []
        self.state.pop("checkout", None)
        arrives = sorted({item["arrives_by"] for item in quote["items"]})
        return (
            f"✅ Purchase confirmed! Order {number}, total {money(self.bill(order)['total'])}, {sum(item['quantity'] for item in quote['items'])} item(s), to {place(order['address'])}, paid with {order['payment']}, "
            f"arriving by {' and '.join(map(written, arrives))}. You can now consult your orders history to see the details of your latest purchase."
        )

    # Our own.

    def quote(self, chosen: dict) -> dict:
        """The order the cart makes, with these choices."""
        if not self.cart:
            raise ToolError("The cart is empty. Add products with add-to-cart")
        address, card = self.state["addresses"][chosen.get("address", 0)], self.state["cards"][chosen.get("card", 0)]
        if card["expires"] < f"{self.today:%Y-%m}":
            raise ToolError(f"{self.said_card(card)} expired in {card['expires']}. Choose another with review-checkout's card: {self.listed_cards()}")
        amazons = self.amazons()
        options, items = self.options(), []
        if "delivery" in chosen and chosen["delivery"] not in options:
            raise ToolError(f"The delivery option {chosen['delivery']} is not offered for this cart. " + (f"Choose with review-checkout one of: {', '.join(options)}" if options else "Its sellers ship everything in it themselves, with no options"))
        delivery = chosen.get("delivery", next(iter(options), None))
        for asin, item in self.cart.items():
            product, quantity = self.products[asin], item["quantity"]
            rate = address["tax_rate"] if product.get("taxable", True) else 0
            ships = {} if by_amazon(product) else {"shipping": (fee := product["shipping"]["price"] * quantity), "shipping_tax": percent(fee, rate)}
            last = options[delivery][2] if by_amazon(product) else product["shipping"]["days"][1]
            items.append({"asin": asin, "quantity": quantity, "price": product["price"], "tax": percent(product["price"] * quantity, rate), "status": "ordered", "arrives_by": business_day(self.today, last).isoformat()} | ships)
        shipping = options[delivery][3] if amazons else 0
        taxed = any(self.products[item["asin"]].get("taxable", True) for item in amazons)
        return {"address": address, "card": card, "options": options, "delivery": delivery, "items": items, "shipping": shipping, "shipping_tax": percent(shipping, address["tax_rate"] if taxed else 0)}

    def amazons(self) -> list[dict]:
        """What Amazon ships of the cart."""
        return [item for item in self.state.get("cart", []) if by_amazon(self.products[item["asin"]])]

    def options(self) -> dict[str, tuple[str, int, int, int]]:
        """How Amazon can ship its part of the cart: name, business days from and to, price; the fastest first."""
        if not (amazons := self.amazons()):
            return {}
        if not self.state["prime"]:
            return {"standard": (*WITHOUT_PRIME, 0 if self.subtotal(amazons) >= FREE_FROM else self.state["standard_shipping"])}
        fastest = max(self.products[item["asin"]].get("prime_days", 2) for item in amazons)
        return {name: (*speed, 0) for name, speed in SPEEDS.items() if speed[2] >= fastest}

    def said_card(self, card: dict) -> str:
        return f"{card['brand']} ending in {card['last4']}"

    def listed_cards(self) -> str:
        return "; ".join(f"{self.said_card(card)}, expires {card['expires']}" for card in self.state["cards"])

    def set_cart_quantity(self, asin: str, quantity: int) -> str:
        product = self.product(asin)
        if (item := self.cart.get(product["asin"])) is None:
            raise ToolError(f"{product['title']} is not in the cart. Add it with add-to-cart first")
        self.enough(product, quantity)
        item["quantity"] = quantity
        return f"The cart now has {quantity} of {product['title']}, {money(product['price'])} each. Cart subtotal: {money(self.subtotal(self.cart.values()))}"

    def review_checkout(self, address: str | None = None, card: str | None = None, deliveryOption: str | None = None) -> str:
        chosen = dict(self.state.get("checkout", {}))
        if address is not None:
            asked, known = set(words(address)), list(map(spellings, self.state["addresses"]))
            found = [at for at, said in enumerate(known) if asked and asked <= {"united", "states", "us", "usa"}.union(*said)]
            exact = [at for at in found if all(asked & word for word in known[at])]
            if len(exact or found) != 1:
                raise ToolError(f"{address!r} fits {len(found)} saved addresses, and must fit one of: {' | '.join(map(place, self.state['addresses']))}. Another has to be added on amazon.com first")
            [chosen["address"]] = exact or found
        if card is not None:
            found = [at for at, known in enumerate(self.state["cards"]) if known["last4"] == card.strip()]
            if not found:
                raise ToolError(f"No saved card ends in {card!r}. The saved ones are: {self.listed_cards()}")
            [chosen["card"]] = found
        if deliveryOption is not None:
            if deliveryOption not in SPEEDS:
                raise ToolError(f"There is no delivery option {deliveryOption!r}. This cart's are: {', '.join(self.options()) or 'none'}")
            chosen["delivery"] = deliveryOption
        quote = self.quote(chosen)
        if chosen:
            self.state["checkout"] = chosen
        order = {"items": quote["items"], "shipping": quote["shipping"], "shipping_tax": quote["shipping_tax"]}
        bill = self.bill(order)
        return shown({
            "account": self.state["user"] | {"prime": self.state["prime"]},
            "deliverTo": place(quote["address"]), "payWith": self.said_card(quote["card"]) + f", expires {quote['card']['expires']}",
            "items": [self.quoted(item) for item in quote["items"]],
            "deliveryOptions": [
                {"id": name, "name": f"{label}, {last if first == last else f'{first}-{last}'} business day{'s' * (last > 1)}", "arrivesBy": written(business_day(self.today, last)), "price": money(price), "selected": name == quote["delivery"]}
                for name, (label, first, last, price) in quote["options"].items()
            ],
            **self.slowest(),
            "orderSummary": {"itemsSubtotal": money(bill["itemsSubtotal"]), "shipping": money(bill["shipping"]), "estimatedTax": money(bill["tax"]), "orderTotal": money(bill["total"])},
            "savedAddresses": list(map(place, self.state["addresses"])), "savedCards": self.listed_cards().split("; "),
            "note": "Nothing is ordered yet. perform-purchase places this order",
        })

    def slowest(self) -> dict[str, str]:
        """What keeps the cart from the faster delivery that other items in it could have."""
        days = {item["asin"]: self.products[item["asin"]].get("prime_days", 2) for item in self.amazons()}
        if not self.state["prime"] or len(set(days.values())) < 2:
            return {}
        slow = [self.products[asin]["title"] for asin, speed in days.items() if speed == max(days.values())]
        return {"deliveryNote": f"Everything Amazon ships in one order has one speed. Slower than the rest of the cart: {'; '.join(slow)}. Ordered separately, the rest can arrive sooner"}

    def quoted(self, item: dict) -> dict:
        product = self.products[item["asin"]]
        said = {"title": product["title"], "asin": item["asin"], "quantity": item["quantity"], "priceEach": money(item["price"]), "itemsPrice": money(item["price"] * item["quantity"])}
        return said | self.seller(product) | ({"sellerShipping": money(item["shipping"])} if "shipping" in item else {}) | {"arrivesBy": written(item["arrives_by"])}

    def get_order_details(self, orderNumber: str) -> str:
        order = self.order(orderNumber)
        told = self.summary(order)
        for said, item in zip(told["items"], order["items"], strict=True):
            said |= {"itemsPrice": money(item["price"] * item["quantity"]), "tax": money(item["tax"])} | self.seller(self.products[item["asin"]])
        return shown(told | {"payment": order["payment"], "orderSummary": {name: money(cents) for name, cents in self.bill(order).items()}})

    def said_return(self, row: dict) -> dict:
        kept = {field: row[field] for field in ("asin", "quantity", "reason", "comments") if field in row}
        status = f"Refund issued {written(row['refunded_on'])}" if "refunded_on" in row else f"Return requested on {written(row['requested_on'])}"
        return {"returnId": row["id"], "title": self.products[row["asin"]]["title"]} | kept | {"status": status, "refund": money(self.refund(row))}

    def cancel_order(self, orderNumber: str, asins: list[str] | None = None) -> str:
        order = self.order(orderNumber)
        held = {item["asin"]: item for item in order["items"]}
        asked = list(held) if asins is None else list(dict.fromkeys(asin.strip().upper() for asin in asins))
        if unknown := [asin for asin in asked if asin not in held]:
            raise ToolError(f"Order {order['number']} has no {', '.join(unknown)}. Its items are: {', '.join(held)}")
        settled = [asin for asin in asked if held[asin]["status"] == "cancelled" or "cancellation_requested" in held[asin]]
        items = [held[asin] for asin in asked if asin not in settled]
        if not items or asins is not None and settled:
            raise ToolError("Nothing was changed: these items are cancelled already, or their cancellation is requested. get-order-details shows the status of each")
        if late := [item for item in items if item["status"] != "ordered"]:
            still = [item["asin"] for item in items if item["status"] == "ordered"]
            raise ToolError(
                "Nothing was cancelled, for these items have entered the shipping process: " + "; ".join(f"{item['asin']}: {self.said_status(item)}" for item in late)
                + ". They can be returned with return-item once delivered" + (f". Still to be cancelled, if asked for alone: {', '.join(still)}" if still else "")
            )
        done, waiting = [], []
        for item in items:
            product = self.products[item["asin"]]
            if not by_amazon(product) and order["placed_on"] < self.today.isoformat():
                item["cancellation_requested"] = True
                waiting.append(product)
                continue
            item["status"] = "cancelled"
            del item["arrives_by"]
            product["stock"] += item["quantity"]
            done.append(product)
        said = [f"Cancelled: {product['title']} ({product['asin']})." for product in done]
        said += [f"Cancellation requested, not yet done: {product['title']} ({product['asin']}). Its seller {product['seller']} has to approve it, as more than 30 minutes have passed." for product in waiting]
        return " ".join([*said, f"The total of order {order['number']} is now {money(self.bill(order)['total'])}."])

    def return_item(self, orderNumber: str, asin: str, quantity: int, reason: str, comments: str | None = None) -> str:
        order, asin = self.order(orderNumber), asin.strip().upper()
        if (item := next((item for item in order["items"] if item["asin"] == asin), None)) is None:
            raise ToolError(f"Order {order['number']} has no {asin}. Its items are: {', '.join(item['asin'] for item in order['items'])}")
        product = self.products[asin]
        if item["status"] != "delivered":
            raise ToolError(f"Only a delivered item can be returned; {product['title']}: {self.said_status(item)}" + (". cancel-order may cancel it" if item["status"] == "ordered" else ""))
        if (last := self.return_by(order, item)) is None:
            raise ToolError(f"{product['title']} is not returnable. If it arrived damaged or defective, the user can contact Amazon's Customer Service")
        if self.today > last:
            raise ToolError(f"{product['title']} is no longer eligible for return: its return window closed on {written(last)}")
        if quantity > (left := item["quantity"] - self.returned(order, item)):
            raise ToolError(f"Only {left} of the {item['quantity']} bought can still be returned; the others were returned already" if left < item["quantity"] else f"Only {left} were bought in this order")
        if not clean(reason):
            raise ToolError("reason must say why the item is returned")
        taken = {row["id"] for row in self.state.get("returns", [])}
        while (new := self.new_number()) in taken:
            pass
        row = {"id": new, "order": order["number"], "asin": asin, "quantity": quantity, "reason": clean(reason), "requested_on": self.today.isoformat()}
        self.state.setdefault("returns", []).append(row | ({"comments": clean(comments)} if clean(comments) else {}))
        after = "Amazon has received the item" if by_amazon(product) else f"the seller {product['seller']}, who first sends a return label or refunds without one within 7 days, has received the item"
        return f"Return {new} requested: {quantity} of {product['title']}. Refund: {money(self.refund(row))} with tax, to {order['payment']}, once {after}. Send it back by {written(last)}."

    def get_product_reviews(self, asin: str) -> str:
        product = self.product(asin)
        own = [row for row in self.state.get("reviews", []) if row["asin"] == product["asin"]]
        own.sort(key=lambda row: (row.get("helpful", 0), row["date"]), reverse=True)
        fields, mine = ("rating", "title", "text"), self.mine.get(product["asin"])
        said = [{"author": row["author"]} | {field: row[field] for field in fields if field in row} | {"date": written(row["date"]), "verifiedPurchase": row["verified"], "helpfulVotes": row.get("helpful", 0)} for row in own]
        yours = {field: mine[field] for field in fields if field in mine} | {"date": written(mine["date"])} if mine else None
        return shown({"asin": product["asin"], "title": product["title"]} | self.rated(product, "ratingsCount") | {"reviews": said, "yourReview": yours, "productUrl": link(product["asin"])})

    def write_review(self, asin: str, rating: int, title: str | None = None, text: str | None = None) -> str:
        product, since = self.product(asin), (self.today - timedelta(365)).isoformat()
        spent = sum(self.bill(order)["total"] for order in self.orders.values() if order["placed_on"] >= since)
        if spent < REVIEWS_FROM:
            raise ToolError(f"Only customers who spent {money(REVIEWS_FROM)} on Amazon.com in the past 12 months can write reviews; this account spent {money(spent)}")
        given = {"title": clean(title), "text": clean(text)}
        review = {"asin": product["asin"], "rating": rating, "date": self.today.isoformat()} | {field: value for field, value in given.items() if value}
        old = self.mine.get(product["asin"])
        self.state["my_reviews"] = [row for row in self.state.get("my_reviews", []) if row is not old] + [review]
        return f"Review of {product['title']} submitted: {rating} out of 5 stars{', in place of the one written before' if old else ''}. Amazon posts it once it has checked it against its Community Guidelines."

    def wish_list(self, name: str | None) -> dict:
        lists = self.state.get("wish_lists", [])
        found = [each for each in lists if name is None or words(each["name"]) == words(name) and (words(name) or each["name"] == name.strip())]
        if not found:
            raise ToolError((f"There is no wish list {name!r}. The lists are: {', '.join(each['name'] for each in lists)}" if lists else "There is no wish list yet") + ". create-wish-list makes one")
        return found[0]

    def get_wish_lists(self) -> str:
        lists = [{"name": each["name"], "items": [
            {"asin": asin, "title": self.products[asin]["title"], "price": money(self.products[asin]["price"]), "availability": self.said_stock(self.products[asin]), "productUrl": link(asin)} for asin in each["asins"]
        ]} for each in self.state.get("wish_lists", [])]
        return shown(lists) if lists else "No wish lists found. create-wish-list makes one"

    def create_wish_list(self, listName: str) -> str:
        name = clean(listName)
        if not name:
            raise ToolError("listName must not be empty")
        if any((words(each["name"]) or each["name"]) == (words(name) or name) for each in self.state.get("wish_lists", [])):
            raise ToolError(f"There is already a wish list {name!r}")
        self.state.setdefault("wish_lists", []).append({"name": name, "asins": []})
        return f"Wish list {name!r} created."

    def add_to_wish_list(self, asin: str, listName: str | None = None) -> str:
        product, each = self.product(asin), self.wish_list(listName)
        if product["asin"] in each["asins"]:
            raise ToolError(f"{product['title']} is already on the wish list {each['name']!r}")
        each["asins"].append(product["asin"])
        return f"{product['title']} added to the wish list {each['name']!r}, which now has {len(each['asins'])} products."

    def remove_from_wish_list(self, asin: str, listName: str | None = None) -> str:
        product, each = self.product(asin), self.wish_list(listName)
        if product["asin"] not in each["asins"]:
            raise ToolError(f"{product['title']} is not on the wish list {each['name']!r}. get-wish-lists shows what is on each")
        each["asins"].remove(product["asin"])
        return f"{product['title']} removed from the wish list {each['name']!r}, which now has {len(each['asins'])} products."
