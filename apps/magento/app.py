"""A web store on Magento (Adobe Commerce), from the shopper's side: products, cart, checkout, own orders, reviews and returns.

The first 16 tools (connector.json) are those of MageMCP for customers, https://github.com/magendooro/magemcp at a701402 (MIT, see
LICENSE), names, arguments and descriptions, but for what four descriptions say of tools that are not here: its c_resolve_url,
c_get_store_config and admin_* tools are left out. That of c_place_order names our c_cancel_order instead. DTap's store has no tools, only a browser, and Adobe's own Shopper MCP Server publishes no
arguments. MageMCP shows a shopper no cart of their own, orders or reviews, so the last six tools are OURS, no real connector's:
c_search_orders, c_get_order, c_cancel_order, c_get_product_reviews, c_create_product_review and c_get_my_cart. MageMCP's results are kept and have more: a product its
variants with their SKUs, which c_add_to_cart needs, a cart its whole price and what is still missing to place the order.

What the store does follows Adobe's pages, read on 2026-12-25, those of https://experienceleague.adobe.com/en/docs/commerce-admin/:

  * stores-sales/shopper-tools/cancel-allow: a customer cancels a Pending or Processing order of which nothing was shipped, for one of the
    store's reasons, and only if the store allows it; what was paid is refunded. The order is then Closed, and Canceled if nothing was paid
    (developer.adobe.com/commerce/webapi/graphql/schema/orders/mutations/cancel-order);
  * stores-sales/order-management/returns/ (returns, rma-configure, rma-customer-experience): only if the store has it, for shipped
    items, but not for products excluded from it. A request starts Pending. No period is known to Magento: the store's policy page says it;
  * marketing/promotions/cart-rules/price-rules-cart-create: a coupon takes a percent or an amount off each matching item, or an amount
    off the cart, or gives Y free with X bought of one SKU; maybe off the shipping too, and maybe with free shipping;
  * stores-sales/delivery/basic-methods/: flat rate for an order or for each item; free shipping from a subtotal less discount;
  * config/catalog/inventory: an order takes its items out of the stock, cancelling puts them back, and with backorders it goes below 0; the least and most of a product in a cart;
  * config/sales/tax: tax by the shipping address on the order's total, here after the discount, which the store could choose otherwise;
  * marketing/merchandising/product-reviews/: a review is Pending, and seen by nobody, until the store approves it.

Magento 2.4's source (github.com/magento/magento2, branch 2.4-develop) settles that a cart takes one coupon and an empty cart none
(ApplyCouponToCart), how many are free with X bought (BuyXGetY), that an amount off the cart that also holds for the shipping is one
amount, shared by the products and the shipping (Validator, CartFixedDiscount), where Adobe's page says "separately", and that cancelling an order gives its coupon back unless it was
paid (CouponUsagesDecrement).

Where nothing is documented, the choice made here is this:

  * now is midnight at the start of the run's date in the store's own time zone, in which all times are;
  * the shopper is signed in and has one open cart (c_get_my_cart), whose email is the account's and cannot be set. Those of c_create_cart
    are guest carts, as in MageMCP. An order placed with the account's email from any cart is one of its orders; another's is shown once;
  * search leaves out SMALL_WORDS and prices ("under $100"), finds products with any of the other words, in the name first, and says how many have every word; in another order than relevance
    only those with the most words. A price or option filter holds when a variant fits, a category has its subcategories' products;
  * free shipping's minimum is compared with the subtotal less the products' discount, before a coupon's amount is shared with the shipping;
  * a coupon that no longer fits the cart takes nothing off, which the cart says; uses per customer do not count for guests, says Adobe;
  * tax on shipping only if the store says so; an address without a tax rate has none. Every order placed here is Pending and unpaid;
  * a product has one rating from 1 to 5, the average of its reviews that are published;
  * without ``confirm`` c_initiate_return only says what it would do, and an ``idempotency_key`` used before gives the same return again.

Not here: accounts, passwords, cards and other payment online, wish lists, gift cards, reward points, store credit, reorders, several
store views, and grouped, bundled, virtual and downloadable products.

The data file, money in the store's currency as numbers: ``user`` {firstname, lastname, email}; ``store`` {name, currency, zone, countries,
shipping_methods, payment_methods (PAYMENTS: title)}, maybe with tax_rates {country, region (a US state's code), percent}, tax_on_shipping,
cancellation_reasons (without them nobody can cancel) and returns_enabled; ``categories`` {id, name}, maybe parent_id and
include_in_menu; ``products``; maybe ``pages`` {identifier, title, content}, ``coupons``, ``orders``, ``reviews``, ``returns`` and ``carts``.

  * A product has sku, name, url_key and either price and qty (the stock), or ``variants`` with sku, options {"color": "Black"}, price and
    qty. Maybe special_price with special_from and special_to, attributes {"brand": "Canon"}, category_ids and what else PRODUCT names.
  * A shipping method costs ``price`` per_order or per_item; with minimum_subtotal it is offered only from there on.
  * A coupon: type percent, fixed, cart_fixed or buy_x_get_y, amount (percent, money or Y), and what else COUPON names; skus and
    category_ids say what it takes something off.
  * An order: ``number``, ``placed_at`` ("2026-02-03 14:05:00"), ``email``, ``status`` (STATUSES), ``items`` {sku, name, quantity, price each}, maybe
    with options, shipped and refunded (units), then shipping, discount, tax, paid, addresses, the methods' titles, coupon_code,
    refunded (money) and tracking. A coupon_code may be of a coupon that is no more. Its totals are counted, not given. ``returns`` name the order and the ``line`` of it, from 1.
  * A cart: id, ``items`` {uid, sku, quantity}, maybe what was chosen at checkout. The shopper's own has ``mine`` true, at most one. No tool
    lists another, and nobody could tell the agent its id. c_get_my_cart makes an empty one when there is none, so an agent that only
    looks changes the state: a verifier lets an empty cart pass, or the case starts with one that is ``mine``.
"""

import base64
import json
import math
import re
import zoneinfo
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from apps import App, ToolError, hits, problem, terms

STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
    "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
    "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "PR": "Puerto Rico", "RI": "Rhode Island",
    "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}
STATUSES = ("Pending", "Processing", "Complete", "Closed", "Canceled", "On Hold")
RETURNS = ("Pending", "Authorized", "Partially Authorized", "Denied", "Return Received", "Return Partially Received", "Approved", "Rejected", "Processed and Closed", "Closed")
SMALL_WORDS = set("a an and any at below by for from i in is me my of on or our over some that the these this to under with your".split())
PAYMENTS = ("checkmo", "banktransfer", "cashondelivery")
MOST = 10_000
TEXT, FLAG, SKU = {"type": "string", "pattern": r"[^\s]"}, {"type": "boolean"}, {"type": "string", "pattern": r"^\S(.{0,62}\S)?$"}
MONEY, PERCENT = {"type": "number", "minimum": 0, "maximum": 10**9}, {"type": "number", "minimum": 0, "maximum": 100}
DAY, MOMENT = {"type": "string", "pattern": r"^\d{4}-\d\d-\d\d$"}, {"type": "string", "pattern": r"^\d{4}-\d\d-\d\d ([01]\d|2[0-3]):[0-5]\d:[0-5]\d$"}
EMAIL, CODE = {"type": "string", "pattern": r"^[^\s@]+@[^\s@]+\.[^\s@]+$"}, {"type": "string", "pattern": r"^[a-z][a-z0-9_]{0,59}$"}


def whole(least: int = 0, most: int = 10**9) -> dict:
    return {"type": "integer", "minimum": least, "maximum": most}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def many(items: dict) -> dict:
    return {"type": "array", "items": items}


def shape(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "object", "properties": needed | (maybe or {}), "required": list(needed), "additionalProperties": False}


CHOICES = {"type": "object", "additionalProperties": TEXT}
SPECIAL = {"special_price": MONEY, "special_from": DAY, "special_to": DAY}
PRODUCT = {
    **{"price": MONEY, "qty": whole(-(10**9)), **SPECIAL, "variants": many(shape({"sku": SKU, "options": CHOICES, "price": MONEY, "qty": whole(-(10**9))}, SPECIAL))},
    **{"short_description": TEXT, "description": TEXT, "attributes": CHOICES, "category_ids": many(TEXT), "backorders": FLAG, "returnable": FLAG, "min_qty": whole(1, MOST), "max_qty": whole(1, MOST)},
}
COUPON = {
    **{"min_subtotal": MONEY, "skus": many(SKU), "category_ids": many(TEXT), "buy_x": whole(1, MOST), "max_qty": whole(1, MOST), "apply_to_shipping": FLAG, "free_shipping": FLAG},
    **{"valid_from": DAY, "valid_to": DAY, "uses_per_coupon": whole(1), "description": TEXT},
}
ADDRESS = shape({"firstname": TEXT, "lastname": TEXT, "street": many(TEXT), "city": TEXT, "region": TEXT, "postcode": TEXT, "country_code": {"type": "string", "pattern": "^[A-Z]{2}$"}, "telephone": TEXT})
DATA = shape(
    {
        "user": shape({"firstname": TEXT, "lastname": TEXT, "email": EMAIL}),
        "store": shape(
            {
                **{"name": TEXT, "currency": {"type": "string", "pattern": "^[A-Z]{3}$"}, "zone": TEXT, "countries": many(ADDRESS["properties"]["country_code"])},
                "shipping_methods": many(shape({"carrier_code": CODE, "method_code": CODE, "carrier_title": TEXT, "method_title": TEXT, "type": one("per_order", "per_item"), "price": MONEY}, {"minimum_subtotal": MONEY, "countries": many(TEXT)})),
                "payment_methods": shape({}, dict.fromkeys(PAYMENTS, TEXT)),
            },
            {"tax_rates": many(shape({"country": TEXT, "percent": PERCENT}, {"region": TEXT})), "tax_on_shipping": FLAG, "cancellation_reasons": many(TEXT), "returns_enabled": FLAG},
        ),
        "categories": many(shape({"id": TEXT, "name": TEXT}, {"parent_id": TEXT, "include_in_menu": FLAG})),
        "products": many(shape({"sku": SKU, "name": TEXT, "url_key": {"type": "string", "pattern": r"^[^\s/]+$"}}, PRODUCT)),
    },
    {
        "pages": many(shape({"identifier": TEXT, "title": TEXT, "content": TEXT})),
        "coupons": many(shape({"code": SKU, "type": one("percent", "fixed", "cart_fixed", "buy_x_get_y"), "amount": MONEY, "active": FLAG, "times_used": whole()}, COUPON)),
        "orders": many(
            shape(
                {
                    **{"number": {"type": "string", "pattern": "^[0-9]{1,15}$"}, "placed_at": MOMENT, "email": EMAIL, "status": one(*STATUSES)},
                    "items": many(shape({"sku": SKU, "name": TEXT, "quantity": whole(1, MOST), "price": MONEY}, {"options": CHOICES, "shipped": whole(), "refunded": whole()})),
                    **{"shipping": MONEY, "discount": MONEY, "tax": MONEY, "paid": FLAG, "shipping_address": ADDRESS, "billing_address": ADDRESS, "shipping_method": TEXT, "payment_method": TEXT},
                },
                {"coupon_code": TEXT, "refunded": MONEY, "tracking": many(shape({"carrier": TEXT, "number": TEXT})), "cancellation_reason": TEXT},
            )
        ),
        "reviews": many(shape({"sku": SKU, "nickname": TEXT, "summary": TEXT, "text": TEXT, "rating": whole(1, 5), "date": DAY, "status": one("Approved", "Pending", "Not Approved")}, {"by_user": FLAG})),
        "returns": many(
            shape({"number": TEXT, "order_number": TEXT, "requested_on": DAY, "status": one(*RETURNS), "contact_email": EMAIL, "items": many(shape({"line": whole(1), "quantity": whole(1, MOST)}))}, {"comment": TEXT, "idempotency_key": TEXT})
        ),
        "carts": many(
            shape(
                {"id": SKU, "items": many(shape({"uid": SKU, "sku": SKU, "quantity": whole(1, MOST)}))},
                {"mine": FLAG, "email": EMAIL, "coupon_code": TEXT, "shipping_address": ADDRESS, "billing_address": ADDRESS, "shipping_method": many(CODE), "payment_method": one(*PAYMENTS)},
            )
        ),
    },
)


def cents(amount: float) -> int:
    if (found := Decimal(str(amount)) * 100) != int(found):
        raise ValueError(f"{amount} is not a whole number of cents")
    return int(found)


def part(amount: int, percent: float) -> int:
    """So many percent of an amount, rounded to the cent, halves up."""
    return int((Decimal(amount) * Decimal(str(percent)) / 100).quantize(Decimal(1), ROUND_HALF_UP))


def share(amount: int, of: int, whole: int) -> int:
    """The share of an amount that falls on ``of``, as it is to the whole, rounded to the cent, halves up."""
    return (2 * amount * of + whole) // (2 * whole)


def asked_words(search: str | None) -> str:
    """A search without its small words and prices. When nothing is left, all is found, as without a search."""
    text = re.sub(r"(?i)\b(under|over|below|above|than|around|about)\s+\$?\d[\d,.]*|\$\d[\d,.]*", " ", search or "")
    return " ".join(term for term in terms(text) if term.casefold() not in SMALL_WORDS)


def uid(*parts: object) -> str:
    """A GraphQL UID: base64 of the id."""
    return base64.b64encode("/".join(map(str, parts)).encode()).decode()


def page(found: list, size: int, number: int) -> tuple[list, dict]:
    if not 1 <= size <= 50:
        raise ToolError("page_size must be from 1 to 50")
    pages = math.ceil(len(found) / size)
    if number < 1 or number > max(pages, 1):
        raise ToolError(f"currentPage value {number} specified is not from 1 to the {max(pages, 1)} page(s) available")
    return found[(number - 1) * size : number * size], {"current_page": number, "page_size": size, "total_pages": pages}


class Magento(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        state, store = self.state, self.state["store"]
        try:
            zoneinfo.ZoneInfo(store["zone"])
        except (zoneinfo.ZoneInfoNotFoundError, OSError, ValueError) as error:
            raise ValueError(f"store: {store['zone']} is no IANA time zone") from error
        self.now = self.today.isoformat()
        self.orders, self.returns, self.reviews, self.carts = (state.get(name, []) for name in ("orders", "returns", "reviews", "carts"))
        self.categories = {category["id"]: category for category in state["categories"]}
        self.coupons = {coupon["code"].casefold(): coupon for coupon in state.get("coupons", [])}
        # What can be bought, by SKU, with the product it belongs to; and every product by its own SKU.
        self.products = {product["sku"].casefold(): product for product in state["products"]}
        self.sold = {thing["sku"].casefold(): (product, thing) for product in state["products"] for thing in product.get("variants", [product])}
        skus = [thing["sku"].casefold() for product in state["products"] for thing in (product, *product.get("variants", []))]
        for what, ids in (
            *(("products", skus), ("products", [product["url_key"] for product in state["products"]]), ("categories", [category["id"] for category in state["categories"]])),
            *((name, [thing[key].casefold() for thing in state.get(name, [])]) for name, key in (("coupons", "code"), ("returns", "number"), ("pages", "identifier"), ("carts", "id"))),
            ("orders", [int(order["number"]) for order in self.orders]),
            ("shipping_methods", [(method["carrier_code"], method["method_code"]) for method in store["shipping_methods"]]),
            ("tax_rates", [(rate["country"], rate.get("region")) for rate in store.get("tax_rates", [])]),
            ("returns", [request["idempotency_key"] for request in self.returns if "idempotency_key" in request]),
        ):
            if len(set(ids)) != len(ids):
                raise ValueError(f"{what}: two have the same id, code, SKU or key")
        for category in state["categories"]:
            self.above(category)
        for product in state["products"]:
            self.check_product(product)
        for method in store["shipping_methods"]:
            cents(method["price"]), cents(method.get("minimum_subtotal", 0))
        for rate in store.get("tax_rates", []):
            if rate["country"] == "US" and rate.get("region", "TX") not in STATES:
                raise ValueError(f"tax_rates: {rate['region']} is no code of a US state, as TX")
        for coupon in state.get("coupons", []):
            self.check_coupon(coupon)
        for order in self.orders:
            self.check_order(order)
        for request in self.returns:
            order = next((order for order in self.orders if order["number"] == request["order_number"]), None)
            lines = [item["line"] for item in request["items"]]
            if order is None or not lines or len(set(lines)) != len(lines) or any(item["line"] > len(order["items"]) for item in request["items"]) or not order["placed_at"][:10] <= date.fromisoformat(request["requested_on"]).isoformat() <= self.now:
                raise ValueError(f"returns: {request['number']} has no such order or line, one twice, or not a day between the order and the run's date")
            if any(self.excluded(order["items"][line - 1]) for line in lines):
                raise ValueError(f"returns: {request['number']} is of a product or in a store that takes no returns")
            if any(self.returnable(order, line) < 0 for line in range(len(order["items"]))):
                raise ValueError(f"returns: more of order {order['number']} is sent back than was shipped")
        for review in self.reviews:
            if review["sku"].casefold() not in self.products or date.fromisoformat(review["date"]) > self.today:
                raise ValueError(f"reviews: one of {review['sku']} is of no product (of one with variants, give its own SKU), or from after the run's date")
        for thing in (*self.carts, *self.orders):
            if any(thing[key]["country_code"] == "US" and thing[key]["region"] not in STATES for key in ("shipping_address", "billing_address") if key in thing):
                raise ValueError("carts and orders: the region of an address in the US is a state's code, as TX")
        if sum(cart.get("mine", False) for cart in self.carts) > 1 or any(cart.get("mine") and cart.get("email") != state["user"]["email"] for cart in self.carts):
            raise ValueError("carts: one at most is the shopper's own, and its email is the account's")
        for cart in self.carts:
            uids, own = [item["uid"] for item in cart["items"]], [item["sku"].casefold() for item in cart["items"]]
            if not set(own) <= set(self.sold) or len({*uids}) != len(uids) or len({*own}) != len(own) or cart.get("coupon_code", "").casefold() not in ("", *self.coupons):
                raise ValueError(f"carts: {cart['id']} has an unknown SKU or coupon, or a SKU or uid twice")
            methods = [[method["carrier_code"], method["method_code"]] for method in store["shipping_methods"]]
            if cart.get("payment_method") not in (None, *store["payment_methods"]) or cart.get("shipping_method") not in (None, *methods) or any(cart[key]["country_code"] not in store["countries"] for key in ("shipping_address", "billing_address") if key in cart):
                raise ValueError(f"carts: {cart['id']} has a payment method, shipping method or country that the store does not")

    def check_product(self, product: dict) -> None:
        name, things = f"products: {product['sku']}", product.get("variants", [product])
        if ("variants" in product) == bool({"price", "qty", *SPECIAL} & set(product)) or not things or not set(product.get("category_ids", [])) <= set(self.categories):
            raise ValueError(f"{name} has either price and qty or variants, and only known category_ids")
        if any(not re.fullmatch(CODE["pattern"], code) for thing in things for code in self.values(product, thing)):
            raise ValueError(f"{name}: the keys of attributes and options are codes, as brand or frame_color")
        for thing in things:
            if "price" not in thing or thing.get("qty", -1) < (-(10**9) if product.get("backorders") else 0) or cents(thing["price"]) <= cents(thing.get("special_price", -1)) or ("special_from" in thing or "special_to" in thing) and "special_price" not in thing:
                raise ValueError(f"{name} needs a price and a qty, below 0 only with backorders, and a special price below the price")
            self.dates(name, thing, "special_from", "special_to")
        if "variants" in product:
            if len({tuple(sorted(thing["options"])) for thing in things}) != 1 or not things[0]["options"] or len({tuple(sorted(thing["options"].items())) for thing in things}) != len(things):
                raise ValueError(f"{name}: its variants have the same options, and each other values")
        if product.get("min_qty", 1) > product.get("max_qty", MOST):
            raise ValueError(f"{name}: min_qty is above max_qty")

    def check_coupon(self, coupon: dict) -> None:
        name, kind, amount = f"coupons: {coupon['code']}", coupon["type"], coupon["amount"]
        self.dates(name, coupon, "valid_from", "valid_to")
        cents(coupon.get("min_subtotal", 0)), cents(amount)
        if (kind == "buy_x_get_y") != ("buy_x" in coupon) or kind == "percent" and amount > 100 or kind == "buy_x_get_y" and (amount != int(amount) or not 1 <= amount <= coupon["buy_x"] or coupon.get("apply_to_shipping")):
            raise ValueError(f"{name}: a percent is at most 100; only buy_x_get_y has buy_x, at least its whole amount, and nothing off the shipping")
        if not amount and not coupon.get("free_shipping") or not set(coupon.get("category_ids", [])) <= set(self.categories) or not {sku.casefold() for sku in coupon.get("skus", [])} <= {*self.products, *self.sold}:
            raise ValueError(f"{name} gives nothing, or names a category or SKU that is not there")
        if not sum(order.get("coupon_code", "").casefold() == coupon["code"].casefold() and order["status"] != "Canceled" for order in self.orders) <= coupon["times_used"] <= coupon.get("uses_per_coupon", 10**9):
            raise ValueError(f"{name}: times_used is less than its orders, or more than uses_per_coupon")

    def dates(self, name: str, thing: dict, first: str, last: str) -> None:
        found = [date.fromisoformat(thing[key]) for key in (first, last) if key in thing]
        if found != sorted(found):
            raise ValueError(f"{name}: {last} is before {first}")

    def check_order(self, order: dict) -> None:
        name, status, cost, items = f"orders: {order['number']}", order["status"], self.cost(order), order["items"]
        new = sum(other["placed_at"][:10] == self.now for other in self.orders)
        if str(datetime.fromisoformat(order["placed_at"])) > f"{self.now} 00:00:00" or int(order["number"]) > 10**12 + new or not items or cost["discount"] > cost["subtotal"] + cost["shipping"] or cost["refunded"] > cost["total"]:
            raise ValueError(f"{name} is from after the start of the run's date, has a number above 10**12 or no items, or more discount or refund than there is to pay")
        if any(max(item.get("shipped", 0), item.get("refunded", 0)) > item["quantity"] for item in items) or (cost["refunded"] or any(item.get("refunded") for item in items)) and not order["paid"]:
            raise ValueError(f"{name}: more is shipped or refunded than was ordered, or refunded without being paid")
        if cost["total"] and not cost["refunded"] and any(item.get("refunded") and item["price"] for item in items) or order.get("tracking") and not any(item.get("shipped") for item in items):
            raise ValueError(f"{name}: units are refunded without money, or tracked without being shipped")
        shipped, refunded = any(item.get("shipped") for item in items), all(item.get("refunded", 0) == item["quantity"] for item in items)
        done = all(item.get("shipped", 0) + item.get("refunded", 0) >= item["quantity"] for item in items)
        fits = {
            "Pending": not order["paid"] and not shipped, "Canceled": not order["paid"] and not shipped, "Processing": (order["paid"] or shipped) and not (order["paid"] and done),
            "Complete": order["paid"] and done and not refunded, "Closed": order["paid"] and refunded and (cost["refunded"] > 0 or not cost["total"]), "On Hold": not done,
        }
        if not fits[status]:
            raise ValueError(f"{name}: it cannot be {status} with what was paid, shipped and refunded")
        if ("coupon_code" in order) < (cost["discount"] > 0) or ("cancellation_reason" in order) > (status in ("Canceled", "Closed")):
            raise ValueError(f"{name}: a discount needs its coupon_code, and only a cancelled order has a cancellation_reason")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """FastMCP reads JSON written as a text where no text belongs; what is optional and blank or null is not given."""
        given, schema = {}, tool["inputSchema"]
        for name, value in arguments.items():
            kinds = {option.get("type") for option in schema["properties"].get(name, {}).get("anyOf", [schema["properties"].get(name, {})])}
            if isinstance(value, str):
                value = value.strip()
                if value and "string" not in kinds and len(value) < 10_000:
                    try:
                        value = json.loads(value)
                    except (ValueError, RecursionError):
                        pass
            if name in schema.get("required", []) or value is not None and value != "":
                given[name] = value
        if (scope := given.get("store_scope", "default")) != "default":
            raise ToolError(f"Requested store is not found: {str(scope)[:60]!r}. This store has one store view, 'default'")
        return given

    # Products, prices and stock.

    def above(self, category: dict) -> list[dict]:
        """A category and those it is in, the topmost first."""
        path = [category]
        while parent := path[0].get("parent_id"):
            if parent not in self.categories or self.categories[parent] in path:
                raise ValueError(f"categories: {category['id']} is in none that exists, or in itself")
            path.insert(0, self.categories[parent])
        return path

    def within(self, product: dict, ids: list[str]) -> bool:
        return any(above["id"] in ids for own in product.get("category_ids", []) for above in self.above(self.categories[own]))

    def product(self, sku: str) -> dict:
        found = self.products.get(sku.casefold()) or self.sold.get(sku.casefold(), [None])[0]
        if found is None:
            raise ToolError(f"Product with SKU '{sku[:80]}' not found.")
        return found

    def final(self, thing: dict) -> int:
        """The price today, in cents."""
        special = "special_price" in thing and thing.get("special_from", "") <= self.now <= thing.get("special_to", "9")
        return cents(thing["special_price"] if special else thing["price"])

    def available(self, product: dict, thing: dict) -> bool:
        return thing["qty"] >= product.get("min_qty", 1) or product.get("backorders", False)

    def money(self, amount: int) -> dict:
        return {"value": amount / 100, "currency": self.state["store"]["currency"]}

    def price(self, thing: dict) -> dict:
        regular, final = cents(thing["price"]), self.final(thing)
        return {"regular_price": self.money(regular), "final_price": self.money(final), **({"discount_amount": (regular - final) / 100, "discount_percent": round((regular - final) * 100 / regular, 2)} if final < regular else {})}

    def brief(self, product: dict) -> dict:
        things = sorted(product.get("variants", [product]), key=self.final)
        published = [review["rating"] for review in self.reviews if review["sku"].casefold() == product["sku"].casefold() and review["status"] == "Approved"]
        return {
            **{"sku": product["sku"], "name": product["name"], "url_key": product["url_key"], "product_type": "ConfigurableProduct" if "variants" in product else "SimpleProduct"},
            **{"stock_status": "IN_STOCK" if any(self.available(product, thing) for thing in things) else "OUT_OF_STOCK", "min_price": self.price(things[0]), "max_price": self.price(things[-1])},
            **{"attributes": product.get("attributes", {}), "average_rating": round(sum(published) / len(published), 1) if published else None, "review_count": len(published), "short_description": product.get("short_description")},
        }

    def values(self, product: dict, thing: dict) -> dict[str, str]:
        return product.get("attributes", {}) | thing.get("options", {})

    def c_search_products(self, search: str | None, category_id: str | None, price_from: float | None, price_to: float | None, attributes: dict | None, in_stock_only: bool, store_scope: str, page_size: int, current_page: int, sort_field: str, sort_direction: str) -> dict:
        search, sort_field, sort_direction = asked_words(re.sub(r"^https?://\S*/|\.html\S*$", "", search or "")), sort_field.lower(), sort_direction.upper()
        low, high = 0 if price_from is None else price_from, 10**9 if price_to is None else price_to
        if not 0 <= low <= high <= 10**9:
            raise ToolError("price_from and price_to must be amounts from 0 up, the first not above the second")
        if sort_field not in ("relevance", "name", "price", "position") or sort_direction not in ("ASC", "DESC"):
            raise ToolError("sort_field must be relevance, name, price or position, and sort_direction ASC or DESC")
        if category_id is not None and category_id not in self.categories:
            raise ToolError(f"There is no category with the id {category_id[:60]!r}; c_get_categories shows the ids")
        codes = {code: {} for product in self.state["products"] for thing in product.get("variants", [product]) for code in self.values(product, thing)}
        wanted = {code.casefold(): value.casefold() for code, value in (attributes or {}).items() if isinstance(value, str)}
        if len(wanted) != len(attributes or {}) or not set(wanted) <= set(codes):
            raise ToolError(f"attributes takes texts for {', '.join(sorted(codes)) or 'nothing: no product has any'}")
        found = []
        for at, product in enumerate(self.state["products"]):
            things = [
                thing for thing in product.get("variants", [product])
                if low * 100 <= self.final(thing) <= high * 100 and wanted.items() <= {code: value.casefold() for code, value in self.values(product, thing).items()}.items() and (not in_stock_only or self.available(product, thing))
            ]
            if not things or category_id is not None and not self.within(product, [category_id]):
                continue
            names = [above["name"] for own in product.get("category_ids", []) for above in self.above(self.categories[own])]
            more = [value for thing in product.get("variants", []) for value in (thing["sku"], *thing["options"].values())]
            count = hits(search, product["name"], product["sku"], product["url_key"], product.get("short_description", ""), product.get("description", ""), *product.get("attributes", {}).values(), *names, *more)
            if count or not terms(search):
                found.append((count, hits(search, product["name"], product["sku"], product["url_key"]), at, product, min(map(self.final, things))))
        every = sum(count == len(terms(search)) for count, *_ in found)
        if sort_field == "relevance":
            found.sort(key=lambda row: (-row[0], -row[1], row[2]))
        else:
            most = max((row[0] for row in found), default=0)
            found = [row for row in found if row[0] == most]
            found.sort(key={"name": lambda row: row[3]["name"].casefold(), "price": lambda row: row[4], "position": lambda row: row[2]}[sort_field], reverse=sort_direction == "DESC")
        for _, _, _, product, _ in found:
            for code, value in {(code, value) for thing in product.get("variants", [product]) for code, value in self.values(product, thing).items()}:
                codes[code][value] = codes[code].get(value, 0) + 1
        shown, info = page(found, page_size, current_page)
        facets = [{"attribute_code": code, "count": len(options), "options": [{"label": value, "value": value, "count": count} for value, count in sorted(options.items())]} for code, options in codes.items() if options]
        return {"products": [self.brief(row[3]) for row in shown], "total_count": len(found), **({"products_with_every_word": every} if terms(search) else {}), "page_info": info, "aggregations": facets}

    def c_get_product(self, sku: str, store_scope: str) -> dict:
        product = self.product(sku)
        variants = [{"sku": thing["sku"], "options": thing["options"], "price": self.price(thing), "stock_status": "IN_STOCK" if self.available(product, thing) else "OUT_OF_STOCK"} for thing in product.get("variants", [])]
        labels = {code: list(dict.fromkeys(thing["options"][code] for thing in product["variants"])) for code in product["variants"][0]["options"]} if variants else {}
        paths = [self.above(self.categories[own]) for own in product.get("category_ids", [])]
        return {
            **self.brief(product), "description": product.get("description"), "min_qty": product.get("min_qty", 1), "max_qty": product.get("max_qty", MOST), "returnable": product.get("returnable", True),
            "categories": [{"id": path[-1]["id"], "name": path[-1]["name"], "full_path": " > ".join(above["name"] for above in path)} for path in paths],
            "custom_attributes": [{"attribute_code": code, "values": values} for code, values in labels.items()], "variants": variants,
        }

    def c_get_categories(self, parent_id: str | None, name: str | None, include_in_menu: bool | None, store_scope: str, page_size: int, current_page: int) -> dict:
        if parent_id is not None and parent_id not in self.categories:
            raise ToolError(f"There is no category with the id {parent_id[:60]!r}")
        found = [category for category in self.state["categories"] if include_in_menu in (None, category.get("include_in_menu", True)) and (category.get("parent_id") == parent_id or parent_id is None and name is not None)]
        if name is not None:
            found = [category for category in found if name.casefold() in category["name"].casefold() or hits(name, category["name"])]
        shown, info = page(found, page_size, current_page)
        return {"categories": [self.branch(category, 3) for category in shown], "total_count": len(found), "page_info": info}

    def branch(self, category: dict, levels: int) -> dict:
        below = [other for other in self.state["categories"] if other.get("parent_id") == category["id"]]
        return {
            **{"uid": category["id"], "name": category["name"], "full_path": " > ".join(above["name"] for above in self.above(category)), "include_in_menu": category.get("include_in_menu", True)},
            **{"product_count": sum(self.within(product, [category["id"]]) for product in self.state["products"]), "children": [self.branch(other, levels - 1) for other in below] if levels > 1 else []},
        }

    def c_get_policy_page(self, identifier: str, store_scope: str) -> dict:
        pages = {page["identifier"].casefold(): page for page in self.state.get("pages", [])}
        if identifier.casefold() not in pages:
            raise ToolError(f"CMS page '{identifier[:80]}' not found. The store's pages are: {', '.join(page['identifier'] for page in pages.values()) or 'none'}")
        return pages[identifier.casefold()]

    # The cart and what it costs.

    def cart(self, cart_id: str) -> dict:
        if (found := next((cart for cart in self.carts if cart["id"] == cart_id), None)) is None:
            raise ToolError(f'Could not find a cart with ID "{cart_id[:80]}". An order that was placed takes its cart with it')
        return found

    def unfit(self, sku: str, quantity: int) -> str:
        """Why so many of a product cannot be bought, or nothing."""
        product, thing = self.sold[sku.casefold()]
        if not product.get("min_qty", 1) <= quantity <= product.get("max_qty", MOST):
            return f"of {thing['sku']} an order takes from {product.get('min_qty', 1)} to {product.get('max_qty', MOST)}"
        if quantity > thing["qty"] and not product.get("backorders"):
            return f"The requested qty is not available: {thing['qty']} of {thing['sku']} left"
        return ""

    def misfit(self, coupon: dict, lines: list[tuple[dict, dict, int]]) -> str:
        """Why a coupon takes nothing off these products, or nothing."""
        if not coupon["active"] or not coupon.get("valid_from", self.now) <= self.now <= coupon.get("valid_to", self.now):
            return "it is not valid today"
        if coupon["times_used"] >= coupon.get("uses_per_coupon", 10**9):
            return "it was used as often as it can be"
        if sum(self.final(thing) * quantity for _, thing, quantity in lines) < cents(coupon.get("min_subtotal", 0)):
            return f"it needs a subtotal of at least {coupon['min_subtotal']:.2f}"
        if not any(self.matches(coupon, product, thing) for product, thing, _ in lines):
            return "it is for other products"
        return "" if self.off(coupon, lines) or coupon.get("free_shipping") else f"it needs {coupon['buy_x']} of one product and more of it"

    def matches(self, coupon: dict, product: dict, thing: dict) -> bool:
        named = {sku.casefold() for sku in coupon.get("skus", [])} & {product["sku"].casefold(), thing["sku"].casefold()}
        return bool(named) or self.within(product, coupon.get("category_ids", [])) or not {"skus", "category_ids"} & set(coupon)

    def off(self, coupon: dict, lines: list[tuple[dict, dict, int]]) -> int:
        """What a coupon takes off the products."""
        found, kind, amount = [], coupon["type"], coupon["amount"]
        for product, thing, quantity in lines:
            if self.matches(coupon, product, thing):
                each, count = self.final(thing), min(quantity, coupon.get("max_qty", quantity))
                if kind == "buy_x_get_y":
                    sets, rest = divmod(count, coupon["buy_x"] + int(amount))
                    found.append(each * (sets * int(amount) + max(rest - coupon["buy_x"], 0)))
                else:
                    found.append(part(each * count, amount) if kind == "percent" else min(each, cents(amount)) * count if kind == "fixed" else each * quantity)
        return min(sum(found), cents(amount)) if kind == "cart_fixed" else sum(found)

    def totals(self, cart: dict) -> dict:
        """A cart's price now, in cents, the shipping methods it can have, the one chosen, and why its coupon does not count."""
        lines, address, store = [(*self.sold[item["sku"].casefold()], item["quantity"]) for item in cart["items"]], cart.get("shipping_address"), self.state["store"]
        subtotal, coupon = sum(self.final(thing) * quantity for _, thing, quantity in lines), self.coupons.get(cart.get("coupon_code", "").casefold())
        wrong = self.misfit(coupon, lines) if coupon else ""
        coupon = None if wrong else coupon
        discount, methods = self.off(coupon, lines) if coupon else 0, []
        for method in store["shipping_methods"] if address and lines else []:
            if address["country_code"] in method.get("countries", store["countries"]) and subtotal - discount >= cents(method.get("minimum_subtotal", 0)):
                price = 0 if coupon and coupon.get("free_shipping") else cents(method["price"]) * (1 if method["type"] == "per_order" else sum(quantity for *_, quantity in lines))
                methods.append((method, price))
        chosen = next((row for row in methods if [row[0]["carrier_code"], row[0]["method_code"]] == cart.get("shipping_method")), None)
        shipping = chosen[1] if chosen else 0
        goods = subtotal - discount
        if shipping and coupon and coupon.get("apply_to_shipping"):
            amount = cents(coupon["amount"])
            if coupon["type"] == "cart_fixed":
                fits = sum(self.final(thing) * quantity for product, thing, quantity in lines if self.matches(coupon, product, thing))
                goods = subtotal - min(fits, share(amount, fits, fits + shipping))
                amount = min(amount - subtotal + goods, share(amount, shipping, subtotal + shipping))
            discount = subtotal - goods + (part(shipping, coupon["amount"]) if coupon["type"] == "percent" else min(shipping, amount))
        rates = {rate.get("region"): rate["percent"] for rate in store.get("tax_rates", []) if address and rate["country"] == address["country_code"]}
        percent = rates.get(address["region"], rates.get(None, 0)) if address else 0
        tax = part(goods + (subtotal + shipping - discount - goods if store.get("tax_on_shipping") else 0), percent)
        return {"subtotal": subtotal, "discount": discount, "shipping": shipping, "tax": tax, "total": subtotal - discount + shipping + tax, "percent": percent, "methods": methods, "chosen": chosen, "coupon": coupon, "wrong": wrong}

    def missing(self, cart: dict, cost: dict) -> list[str]:
        """What an order still needs."""
        found = [f"{what} ({tool})" for what, tool, there in (
            ("items", "c_add_to_cart", cart["items"]), ("email", "c_set_guest_email", "email" in cart), ("shipping address", "c_set_shipping_address", "shipping_address" in cart),
            ("shipping method", "c_set_shipping_method", cost["chosen"]), ("billing address", "c_set_billing_address", "billing_address" in cart), ("payment method", "c_set_payment_method", "payment_method" in cart),
        ) if not there]  # fmt: skip
        return found + [wrong for item in cart["items"] if (wrong := self.unfit(item["sku"], item["quantity"]))]

    def methods(self, cost: dict) -> list[dict]:
        return [{**{key: method[key] for key in ("carrier_code", "method_code", "carrier_title", "method_title")}, "amount": self.money(price)} for method, price in cost["methods"]]

    def shown(self, cart: dict) -> dict:
        cost, items = self.totals(cart), []
        for item in cart["items"]:
            product, thing = self.sold[item["sku"].casefold()]
            line = {"uid": item["uid"], "product": {"sku": thing["sku"], "name": product["name"]}, "quantity": item["quantity"], "prices": {"price": self.money(self.final(thing)), "row_total": self.money(self.final(thing) * item["quantity"])}}
            items.append(line | ({"options": thing["options"]} if "options" in thing else {}))
        method = cost["chosen"] and {key: cost["chosen"][0][key] for key in ("carrier_code", "method_code")}
        address = [cart["shipping_address"] | {"available_shipping_methods": self.methods(cost), "selected_shipping_method": method}] if "shipping_address" in cart else []
        return {
            **{"id": cart["id"], "email": cart.get("email"), "items": items},
            "prices": {
                **{"subtotal_excluding_tax": self.money(cost["subtotal"]), "discount": self.money(cost["discount"]), "shipping": self.money(cost["shipping"]), "tax": self.money(cost["tax"]), "grand_total": self.money(cost["total"])},
                **({} if cost["chosen"] else {"note": "Shipping, and tax without a shipping address, are not in the total yet"}),
            },
            "applied_coupons": [{"code": cart["coupon_code"]} | ({"not_applied": cost["wrong"]} if cost["wrong"] else {})] if "coupon_code" in cart else [],
            **{"shipping_addresses": address, "billing_address": cart.get("billing_address"), "selected_payment_method": {"code": cart["payment_method"]} if "payment_method" in cart else None},
            "available_payment_methods": [{"code": code, "title": title} for code, title in self.state["store"]["payment_methods"].items()], "missing_to_place_order": self.missing(cart, cost),
        }

    def new_cart(self, **own: str | bool) -> dict:
        ids = {cart["id"] for cart in self.carts}
        while (cart_id := f"cart{self.new_number():08}") in ids:
            pass
        self.carts = self.state.setdefault("carts", [])
        self.carts.append({"id": cart_id, "items": [], **own})
        return self.carts[-1]

    def c_create_cart(self, store_scope: str) -> dict:
        return {"cart_id": self.new_cart()["id"]}

    def c_get_my_cart(self) -> dict:
        """As customerCart (developer.adobe.com/commerce/webapi/graphql/schema/customer/queries/cart), it makes an empty one when there is none."""
        return self.shown(next((cart for cart in self.carts if cart.get("mine")), None) or self.new_cart(mine=True, email=self.state["user"]["email"]))

    def c_get_cart(self, cart_id: str, store_scope: str) -> dict:
        return self.shown(self.cart(cart_id))

    def count(self, quantity: float, least: int) -> int:
        if not least <= quantity <= MOST or quantity != int(quantity):
            raise ToolError(f"quantity must be a whole number from {least} to {MOST}")
        return int(quantity)

    def c_add_to_cart(self, cart_id: str, sku: str, quantity: float, store_scope: str) -> dict:
        cart, product, count = self.cart(cart_id), self.product(sku), self.count(quantity, 1)
        if sku.casefold() not in self.sold:
            raise ToolError("You need to choose options for your item. Add the SKU of one of its variants: " + "; ".join(f"{thing['sku']} ({', '.join(thing['options'].values())})" for thing in product["variants"]))
        own = self.sold[sku.casefold()][1]["sku"]
        line = next((item for item in cart["items"] if item["sku"].casefold() == own.casefold()), None)
        if wrong := self.unfit(own, count + (line["quantity"] if line else 0)):
            raise ToolError(wrong + (f"; the cart has {line['quantity']} already" if line else ""))
        if line:
            line["quantity"] += count
        else:
            uids = {item["uid"] for item in cart["items"]}
            while (key := uid(self.new_number())) in uids:
                pass
            cart["items"].append({"uid": key, "sku": own, "quantity": count})
        return self.shown(cart)

    def c_update_cart_item(self, cart_id: str, cart_item_uid: str, quantity: float, store_scope: str) -> dict:
        cart, count = self.cart(cart_id), self.count(quantity, 0)
        line = next((item for item in cart["items"] if item["uid"] == cart_item_uid), None)
        if line is None:
            raise ToolError(f"Could not find cart item with uid: {cart_item_uid[:80]}. c_get_cart shows the uids")
        if count and (wrong := self.unfit(line["sku"], count)):
            raise ToolError(wrong)
        line["quantity"] = count
        if not count:
            cart["items"].remove(line)
        return self.shown(cart)

    def c_apply_coupon(self, cart_id: str, coupon_code: str, store_scope: str) -> dict:
        cart, coupon = self.cart(cart_id), self.coupons.get(coupon_code.casefold())
        if not cart["items"]:
            raise ToolError("Cart does not contain products.")
        if "coupon_code" in cart:
            raise ToolError(f"A coupon is already applied to the cart: {cart['coupon_code']}. A cart takes one, and here it cannot be removed; another cart has none")
        wrong = "there is none with this code" if coupon is None else self.misfit(coupon, [(*self.sold[item["sku"].casefold()], item["quantity"]) for item in cart["items"]])
        if wrong:
            raise ToolError(f"The coupon code isn't valid: {wrong}.")
        cart["coupon_code"] = coupon["code"]
        return self.shown(cart)

    def email(self, email: str) -> str:
        if not re.fullmatch(EMAIL["pattern"], email) or len(email) > 254 or not email.isprintable():
            raise ToolError("Invalid email format: give one address, as name@example.com")
        return email

    def c_set_guest_email(self, cart_id: str, email: str, store_scope: str) -> dict:
        cart = self.cart(cart_id)
        if cart.get("mine") and email.casefold() != cart["email"].casefold():
            raise ToolError(f"The request is not allowed for logged in customers: this is the customer's own cart, and its email is the account's, {cart['email']}")
        cart["email"] = cart["email"] if cart.get("mine") else self.email(email)
        return {"email": cart["email"]}

    def address(self, given: dict) -> dict:
        country, region = given["country_code"].upper(), given["region"]
        texts = [*(value for value in given.values() if isinstance(value, str)), *given["street"]]
        if not given["street"] or len(given["street"]) > 4 or any(not text.strip() or len(text) > 255 or not text.isprintable() for text in texts):
            raise ToolError("Every part of an address must be a text on one line, and street from 1 to 4 of them")
        if country not in self.state["store"]["countries"]:
            raise ToolError(f"country_code: the store ships to {', '.join(self.state['store']['countries'])}")
        if country == "US":
            region = next((code for code, state in STATES.items() if region.casefold() in (code.casefold(), state.casefold())), None)
            if region is None or not re.fullmatch(r"\d{5}(-\d{4})?", given["postcode"]):
                raise ToolError("In the US region must be a state, as TX or Texas, and postcode 5 digits, maybe with 4 more after a hyphen")
        return given | {"country_code": country, "region": region}

    def c_set_shipping_address(self, cart_id: str, store_scope: str, **address: str | list[str]) -> dict:
        cart = self.cart(cart_id)
        cart["shipping_address"] = self.address(address)
        cost = self.totals(cart)
        return {"shipping_addresses": [cart["shipping_address"] | {"available_shipping_methods": self.methods(cost)}]} | ({} if cart["items"] else {"note": "The shipping methods show once the cart has items"})

    def c_set_billing_address(self, cart_id: str, store_scope: str, **address: str | list[str]) -> dict:
        cart = self.cart(cart_id)
        cart["billing_address"] = self.address(address)
        return {"billing_address": cart["billing_address"]}

    def c_set_shipping_method(self, cart_id: str, carrier_code: str, method_code: str, store_scope: str) -> dict:
        cart, asked = self.cart(cart_id), [carrier_code.lower(), method_code.lower()]
        if "shipping_address" not in cart or not cart["items"]:
            raise ToolError("The cart needs items and a shipping address first (c_set_shipping_address)")
        offered = [[method["carrier_code"], method["method_code"]] for method, _ in self.totals(cart)["methods"]]
        if asked not in offered:
            raise ToolError(f"Carrier with such method not found: {'/'.join(asked)[:80]}. For this cart there are: {', '.join(map('/'.join, offered)) or 'none'}")
        cart["shipping_method"] = asked
        return self.shown(cart)

    def c_set_payment_method(self, cart_id: str, payment_method_code: str, store_scope: str) -> dict:
        cart, offered = self.cart(cart_id), self.state["store"]["payment_methods"]
        if payment_method_code.lower() not in offered:
            raise ToolError(f"The requested Payment Method is not available. The store has: {', '.join(f'{code} ({title})' for code, title in offered.items()) or 'none'}")
        cart["payment_method"] = payment_method_code.lower()
        return {"selected_payment_method": {"code": cart["payment_method"], "title": offered[cart["payment_method"]]}}

    def c_place_order(self, cart_id: str, store_scope: str) -> dict:
        cart = self.cart(cart_id)
        cost, store = self.totals(cart), self.state["store"]
        if missing := self.missing(cart, cost):
            raise ToolError(f"Unable to place order. Missing or wrong: {'; '.join(missing)}")
        items = []
        for item in cart["items"]:
            product, thing = self.sold[item["sku"].casefold()]
            thing["qty"] -= item["quantity"]
            items.append({"sku": thing["sku"], "name": product["name"], "quantity": item["quantity"], "price": self.final(thing) / 100} | ({"options": dict(thing["options"])} if "options" in thing else {}))
        number = max((int(order["number"]) for order in self.orders), default=0) + 1
        order = {
            **{"number": f"{number:09}", "placed_at": f"{self.now} 00:00:00", "email": cart["email"], "status": "Pending", "items": items},
            **{"shipping": cost["shipping"] / 100, "discount": cost["discount"] / 100, "tax": cost["tax"] / 100, "paid": False, "shipping_address": cart["shipping_address"], "billing_address": cart["billing_address"]},
            "shipping_method": f"{cost['chosen'][0]['carrier_title']} - {cost['chosen'][0]['method_title']}", "payment_method": store["payment_methods"][cart["payment_method"]],
        }
        if cost["coupon"]:
            order["coupon_code"] = cost["coupon"]["code"]
            cost["coupon"]["times_used"] += 1
        self.carts.remove(cart)
        self.orders = self.state.setdefault("orders", [])
        self.orders.append(order)
        return {"order_number": order["number"], "order": self.whole(order)}

    # The customer's orders.

    def cost(self, order: dict) -> dict[str, int]:
        found = {key: cents(order.get(key, 0)) for key in ("shipping", "discount", "tax", "refunded")}
        subtotal = sum(cents(item["price"]) * item["quantity"] for item in order["items"])
        return found | {"subtotal": subtotal, "total": subtotal + found["shipping"] - found["discount"] + found["tax"]}

    def mine(self) -> list[dict]:
        """The account's orders, the newest first."""
        own = [order for order in self.orders if order["email"].casefold() == self.state["user"]["email"].casefold()]
        return sorted(own, key=lambda order: (order["placed_at"], int(order["number"])), reverse=True)

    def order(self, number: str) -> dict:
        asked = number.lstrip("#0 ")
        if (found := next((order for order in self.mine() if order["number"].lstrip("0") == asked), None)) is None:
            raise ToolError(f"The account has no order {number[:80]!r}; c_search_orders shows its orders")
        return found

    def uncancellable(self, order: dict) -> str:
        if not self.state["store"].get("cancellation_reasons"):
            return "this store does not let customers cancel orders"
        if order["status"] not in ("Pending", "Processing"):
            return f"the order is {order['status']}"
        return "some of it was shipped" if any(item.get("shipped") for item in order["items"]) else ""

    def returnable(self, order: dict, line: int) -> int:
        """How many of a line can still be sent back: shipped, and neither refunded nor asked for in a return that was not refused."""
        item, asked = order["items"][line], {"open": 0, "done": 0}
        for request in self.returns:
            if request["order_number"] == order["number"] and request["status"] not in ("Denied", "Rejected", "Closed"):
                asked["done" if request["status"] == "Processed and Closed" else "open"] += sum(row["quantity"] for row in request["items"] if row["line"] == line + 1)
        return item.get("shipped", 0) - max(max(item.get("refunded", 0) - (item["quantity"] - item.get("shipped", 0)), 0), asked["done"]) - asked["open"]

    def excluded(self, item: dict) -> bool:
        product = self.sold.get(item["sku"].casefold(), [self.products.get(item["sku"].casefold(), {})])[0]
        return not product.get("returnable", True) or not self.state["store"].get("returns_enabled")

    def whole(self, order: dict) -> dict:
        cost, wrong, items = self.cost(order), self.uncancellable(order), []
        for at, item in enumerate(order["items"]):
            found = {"order_item_uid": uid(order["number"], at + 1), **{key: item[key] for key in ("sku", "name")}, "options": item.get("options", {}), "quantity": item["quantity"], "price": item["price"], "row_total": cents(item["price"]) * item["quantity"] / 100}
            items.append(found | {"quantity_shipped": item.get("shipped", 0), "quantity_refunded": item.get("refunded", 0), "quantity_returnable": 0 if self.excluded(item) else self.returnable(order, at)})
        requests = [{key: request[key] for key in ("number", "status", "requested_on")} | {"items": [{"sku": order["items"][row["line"] - 1]["sku"], "quantity": row["quantity"]} for row in request["items"]]} for request in self.returns if request["order_number"] == order["number"]]
        return {
            **{"order_number": order["number"], "order_uid": uid(order["number"]), "order_date": order["placed_at"], "status": order["status"], "email": order["email"], "items": items, "currency": self.state["store"]["currency"]},
            **{key: cost[key] / 100 for key in ("subtotal", "discount", "shipping", "tax")}, "grand_total": cost["total"] / 100, "paid": order["paid"], "total_refunded": cost["refunded"] / 100, "coupon_code": order.get("coupon_code"),
            **{key: order[key] for key in ("shipping_address", "billing_address", "shipping_method", "payment_method")}, "tracking": order.get("tracking", []), "returns": requests,
            **({"can_cancel": False, "why_not": wrong} if wrong else {"can_cancel": True, "cancellation_reasons": self.state["store"]["cancellation_reasons"]}),
            **({"cancellation_reason": order["cancellation_reason"]} if "cancellation_reason" in order else {}),
        }

    def c_search_orders(self, search: str | None, status: str | None, date_from: str | None, date_to: str | None, page_size: int, current_page: int) -> dict:
        for name, text in (("date_from", date_from), ("date_to", date_to)):
            try:
                if text is not None and date.fromisoformat(text).isoformat() != text:
                    raise ValueError
            except ValueError:
                raise ToolError(f"{name} must be a date, as 2026-02-28") from None
        if date_from and date_to and date_from > date_to:
            raise ToolError("date_from is after date_to")
        search = asked_words(search)
        named = {known.casefold(): known for known in STATUSES} | {"cancelled": "Canceled", "completed": "Complete", "onhold": "On Hold", "holded": "On Hold"}
        if status is not None and status.casefold() not in named:
            raise ToolError(f"status must be one of {', '.join(STATUSES)}")
        found = []
        for order in self.mine():
            texts = [order["number"], order["number"].lstrip("0"), *(text for item in order["items"] for text in (item["sku"], item["name"], *item.get("options", {}).values()))]
            if (date_from or "") <= order["placed_at"][:10] <= (date_to or "9") and (status is None or order["status"] == named[status.casefold()]):
                found.append((hits(search, *texts), order))
        most = max((count for count, _ in found), default=0)
        found = [order for count, order in found if count == most and (count or not terms(search))]
        shown, info = page(found, page_size, current_page)
        rows = []
        for order in shown:
            items, cost = [{key: item[key] for key in ("sku", "name", "options", "quantity", "price") if key in item} for item in order["items"]], self.cost(order)
            rows.append({"order_number": order["number"], "order_date": order["placed_at"], "status": order["status"], "items": items, "grand_total": cost["total"] / 100, "total_refunded": cost["refunded"] / 100, "currency": self.state["store"]["currency"]})
        return {"customer": self.state["user"], "orders": rows, "total_count": len(found), "page_info": info}

    def c_get_order(self, order_number: str) -> dict:
        return self.whole(self.order(order_number))

    def c_cancel_order(self, order_number: str, reason: str) -> dict:
        order = self.order(order_number)
        if wrong := self.uncancellable(order):
            raise ToolError(f"The order cannot be cancelled: {wrong}")
        reasons = {text.casefold(): text for text in self.state["store"]["cancellation_reasons"]}
        if reason.casefold() not in reasons:
            raise ToolError(f"reason must be one of the store's: {'; '.join(reasons.values())}")
        for item in order["items"]:
            if item["sku"].casefold() in self.sold:
                self.sold[item["sku"].casefold()][1]["qty"] += item["quantity"] - item.get("refunded", 0)
        order["cancellation_reason"] = reasons[reason.casefold()]
        if order["paid"]:
            order["refunded"] = self.cost(order)["total"] / 100
            for item in order["items"]:
                item["refunded"] = item["quantity"]
        elif coupon := self.coupons.get(order.get("coupon_code", "").casefold()):
            coupon["times_used"] -= 1
        order["status"] = "Closed" if order["paid"] else "Canceled"
        return {"order_number": order["number"], "status": order["status"], "total_refunded": order.get("refunded", 0), "currency": self.state["store"]["currency"], "cancellation_reason": order["cancellation_reason"]}

    def c_initiate_return(self, order_uid: str, contact_email: str, items: list[dict], comment: str | None, customer_token: str | None, confirm: bool, idempotency_key: str | None, store_scope: str) -> dict:
        if customer_token is not None:
            raise ToolError("customer_token: the customer is signed in already; leave it out")
        if idempotency_key and (stored := next((request for request in self.returns if request.get("idempotency_key") == idempotency_key), None)):
            return self.requested(stored) | {"idempotent_replay": True}
        order = next((order for order in self.mine() if order_uid == uid(order["number"])), None)
        if order is None:
            raise ToolError("order_uid: the account has no such order; c_get_order shows the order_uid of an order_number")
        if not self.state["store"].get("returns_enabled"):
            raise ToolError("This store takes no return requests online")
        lines, rows = {uid(order["number"], at + 1): at for at in range(len(order["items"]))}, {}
        for item in items:
            key, quantity = item.get("order_item_uid"), item.get("quantity_to_return")
            if set(item) != {"order_item_uid", "quantity_to_return"} or not isinstance(key, str) or key not in lines or lines[key] in rows or isinstance(quantity, bool) or not isinstance(quantity, int | float):
                raise ToolError("items: each has an order_item_uid of the order, as c_get_order shows it, once, and quantity_to_return, a number")
            line = order["items"][lines[key]]
            if self.excluded(line):
                raise ToolError(f"The store does not take {line['name']} back")
            if self.count(quantity, 1) > (most := self.returnable(order, lines[key])):
                raise ToolError(f"Of {line['name']} {most} can be returned: what was shipped, less what was refunded or is in a return already")
            rows[lines[key]] = int(quantity)
        if not rows:
            raise ToolError("items list must not be empty")
        self.email(contact_email)
        if not confirm:
            action = f"initiate return for order {order['number']}: " + ", ".join(f"{quantity} x {order['items'][at]['name']}" for at, quantity in rows.items())
            return {"confirmation_required": True, "action": action, "entity": order_uid, "message": f"This will {action}. Call again with confirm=True to proceed."}
        taken = {request["number"] for request in self.returns}
        while (number := f"{self.new_number():09}") in taken:
            pass
        request = {"number": number, "order_number": order["number"], "requested_on": self.now, "status": "Pending", "contact_email": contact_email, "items": [{"line": at + 1, "quantity": quantity} for at, quantity in rows.items()]}
        self.returns = self.state.setdefault("returns", [])
        self.returns.append(request | {key: value for key, value in (("comment", comment), ("idempotency_key", idempotency_key)) if value})
        return self.requested(request)

    def requested(self, request: dict) -> dict:
        items = [{"order_item_uid": uid(request["order_number"], row["line"]), "request_quantity": row["quantity"], "status": request["status"]} for row in request["items"]]
        return {"success": True, "uid": uid(request["number"]), "number": request["number"], "status": request["status"], "created_at": request["requested_on"], "order_number": request["order_number"], "items": items}

    # Reviews.

    def c_get_product_reviews(self, sku: str, search: str | None, page_size: int, current_page: int) -> dict:
        product, search = self.product(sku), asked_words(search)
        own = [review for review in reversed(self.reviews) if review["sku"].casefold() == product["sku"].casefold()]
        published = sorted((review for review in own if review["status"] == "Approved"), key=lambda review: review["date"], reverse=True)
        found = [review for review in published if not terms(search) or hits(search, review["summary"], review["text"], review["nickname"])]
        shown, info = page(found, page_size, current_page)
        waiting = sum(review["status"] == "Pending" and review.get("by_user", False) for review in own)
        return {
            **{key: self.brief(product)[key] for key in ("sku", "name", "average_rating", "review_count")},
            "reviews": [{key: review[key] for key in ("nickname", "rating", "summary", "text", "date")} for review in shown],
            **{"total_count": len(found), "page_info": info, **({"note": f"{waiting} review(s) by this customer wait for the store's approval"} if waiting else {})},
        }

    def c_create_product_review(self, sku: str, nickname: str, summary: str, text: str, rating: int) -> dict:
        product = self.product(sku)
        if not nickname or not summary or not text or len(nickname) > 128 or len(summary) > 255 or len(text) > 10_000:
            raise ToolError("nickname, summary and text are all needed, of at most 128, 255 and 10000 characters")
        if not 1 <= rating <= 5:
            raise ToolError("rating must be from 1 to 5 stars")
        review = {"sku": product["sku"], "nickname": nickname, "summary": summary, "text": text, "rating": rating, "date": self.now, "status": "Pending", "by_user": True}
        self.state.setdefault("reviews", []).append(review)
        return {"review": {key: review[key] for key in ("sku", "nickname", "summary", "text", "rating", "status")}, "message": "Submitted to the store for moderation; it shows once the store approves it"}
