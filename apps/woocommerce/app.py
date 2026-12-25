"""WooCommerce from the side of the shop's owner, through the tools of lockon-n/woocommerce-mcp.

The tools have the names and arguments of https://github.com/lockon-n/woocommerce-mcp at efdbe05a (version 1.0.6), a connector to
WooCommerce's REST API, which the benchmark Toolathlon uses. It says MIT but has no licence file, so nothing is copied from it:
every description in connector.json is ours. WooCommerce's own MCP server has only three general tools, which find and run
"abilities". Of the 55 tools these 25 are for the daily work on products, orders, customers, coupons and sales; left out are the
batches, tags, totals by kind, shipping, taxes, payments, settings, webhooks and the system, and what another tool does as well.

The fields are those of https://woocommerce.github.io/woocommerce-rest-api-docs/, and the rules those of that page and of these under
https://woocommerce.com/document/, all read on 2026-12-25:

  * managing-orders/order-statuses/: Processing, Completed and On hold take the items out of the stock; Cancelled and Failed put
    them back. ``set_paid`` makes an order Processing;
  * woocommerce-refunds/: a refund is automatic (``refundPayment``), through the payment method, or only recorded, and then the owner
    has to return the money; cash on delivery and checks have no automatic one. Units refunded go back to the stock, an amount
    alone does not. Only when all is refunded does the order become Refunded. Changing the status refunds nobody;
  * the REST API's server-computed refunds: a line is refunded by ``quantity``, with its tax, or by ``refund_total``, tax included; an
    ``amount`` is at least what the lines come to and at most what is left of the order;
  * coupon-management/: codes are the same in capitals or not, a coupon cannot be used from its expiry date on, and the minimum
    spend is at most the maximum.

Different here, and so ours:

  * a list says how many there are in all; the connector drops that. An order shows its notes, which no tool of its lists;
  * a search takes any word, in a product's name, SKU, descriptions or variations, and gives those with the most words, best first,
    or in the order asked for;
  * the sales report's sums are WooCommerce's (includes/admin/reports/class-wc-report-sales-by-date.php, trunk): of orders that are
    Processing, On hold, Completed or Refunded; ``total_sales``, ``total_tax`` and ``total_shipping`` are after refunds, and ``net_sales`` is
    the first less the other two. Ours is that all counts on the day the order was made, refunds too; that an amount refunded for no
    line counts for goods, shipping and tax alike; and that units exclude the refunded ones, all those of a Refunded order. No day
    after today counts. A week is the last seven days, today with them;
  * the low stock report, which the REST API does not have: published products and variations whose stock is counted and at most their
    ``low_stock_amount``, or the store's.

Not documented, and so ours:

  * "now" is midnight at the start of the run's date, in the shop's time zone, as all times are;
  * ``set_paid`` does so to an order that is Pending, On hold, Failed or Cancelled. An order becomes paid with Processing, cash on
    delivery only with Completed;
  * between Processing, On hold and Completed no stock moves, and what an order took of a stock not counted then is nothing.
    ``date_completed`` goes when a Completed order gets another status than Refunded;
  * a coupon keeps its count of uses under a new code, and a new coupon starts at none;
  * Pending also puts items back. An order that needs more than there is, without backorders, is refused, and so is a change of a
    Refunded order. The status Refunded given by hand to a paid order records a refund of all that is left, without stock or money;
  * a new order has the prices of the day and the store's one ``tax``, wherever it goes, and the customer's addresses unless given. Its
    lines cannot be changed later;
  * a sale price must be below the regular one, and an empty one ends the sale;
  * an unpaid order cannot be refunded. The last units of a line get all that is left of it;
  * no note is written and no email sent by the shop itself; a category's products are also those of the categories in it;
  * a product or coupon deleted without ``force`` is in the trash, and in no list.

The data has all prices as text, "12.50": ``store`` (``name``, ``url``, ``currency``, maybe ``low_stock_amount``, else 2, and ``tax``: ``label``,
``percent`` and ``on_shipping``), and maybe ``categories``, ``products``, ``reviews``, ``customers``, ``coupons`` and ``orders``. The constants below name
every field. A product of the type variable has ``variations`` with prices and stock of their own. An order has what was bought
(``line_items``, each with its ``subtotal`` before and ``total`` after discounts, and ``total_tax``), ``shipping_lines``, ``fee_lines``, ``coupon_lines``
with their ``discount``, ``refunds`` and ``notes``. ``customer_id`` 0 is a guest. A line's ``taken``, the units it holds of the stock, is its unrefunded
ones when the status takes stock and the stock is counted, unless given. A coupon's ``used_in``, the ids of the orders it was used in,
is needed only when its code was another one then. Not given but counted are prices now, stock status, totals of orders, units
sold, ratings, products in a category and uses of a coupon.
"""

import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from apps import App, ToolError, hits, problem, terms

STATUSES = ("pending", "processing", "on-hold", "completed", "cancelled", "refunded", "failed")
TAKING, SOLD = ("processing", "on-hold", "completed"), ("processing", "on-hold", "completed", "refunded")
# The payment methods without automatic refunds: cash on delivery, bank transfer and check.
OFFLINE = ("cod", "bacs", "cheque")

TEXT, SOME, FLAG = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "boolean"}
ID, COUNT = {"type": "integer", "minimum": 1, "maximum": 10**9}, {"type": "integer", "minimum": 0, "maximum": 10**6}
MONEY = {"type": "string", "pattern": r"^[0-9]{1,7}(\.[0-9]{1,2})?$"}
MOMENT = {"type": "string", "pattern": "^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}


def of(items: dict[str, Any], **limits: int) -> dict[str, Any]:
    return {"type": "array", "items": items, **limits}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


ADDRESS = shape({}, {key: TEXT for key in ("first_name", "last_name", "company", "address_1", "address_2", "city", "state", "postcode", "country", "email", "phone")})
SOLD_AS = {
    **{"sku": TEXT, "sale_price": MONEY, "date_on_sale_from": MOMENT, "date_on_sale_to": MOMENT, "manage_stock": FLAG},
    **{"stock_quantity": {"type": "integer", "minimum": -(10**6), "maximum": 10**6}, "stock_status": {"type": "string", "enum": ["instock", "outofstock", "onbackorder"]}},
    **{"backorders": {"type": "string", "enum": ["no", "notify", "yes"]}, "low_stock_amount": COUNT, "weight": TEXT},
}
VARIATION = shape({"id": ID, "attributes": of(shape({"name": SOME, "option": SOME}), minItems=1), "regular_price": MONEY}, SOLD_AS)
PRODUCT = shape(
    {"id": ID, "name": SOME, "type": {"type": "string", "enum": ["simple", "variable", "grouped", "external"]}, "status": {"type": "string", "enum": ["publish", "draft", "private", "pending", "trash"]}, "date_created": MOMENT},
    {
        **{**SOLD_AS, "regular_price": MONEY, "slug": SOME, "description": TEXT, "short_description": TEXT, "featured": FLAG, "date_modified": MOMENT},
        **{"catalog_visibility": {"type": "string", "enum": ["visible", "catalog", "search", "hidden"]}, "tax_status": {"type": "string", "enum": ["taxable", "none"]}},
        **{"categories": of(ID), "images": of(shape({"src": SOME}, {"alt": TEXT})), "variations": of(VARIATION)},
    },
)
CATEGORY = shape({"id": ID, "name": SOME, "slug": SOME}, {"parent": COUNT, "description": TEXT, "display": TEXT})
REVIEW = shape({"id": ID, "product_id": ID, "date_created": MOMENT, "status": {"type": "string", "enum": ["approved", "hold", "spam", "trash"]}, "reviewer": SOME, "review": TEXT, "rating": {"type": "integer", "minimum": 0, "maximum": 5}}, {"reviewer_email": TEXT, "verified": FLAG})
CUSTOMER = shape({"id": ID, "email": SOME, "first_name": TEXT, "last_name": TEXT, "date_created": MOMENT}, {"username": SOME, "role": {"type": "string", "enum": ["customer", "administrator", "shop_manager"]}, "billing": ADDRESS, "shipping": ADDRESS, "date_modified": MOMENT})
COUPON = shape(
    {"id": ID, "code": SOME, "discount_type": {"type": "string", "enum": ["percent", "fixed_cart", "fixed_product"]}, "amount": MONEY, "date_created": MOMENT},
    {
        **{"status": {"type": "string", "enum": ["publish", "trash"]}, "description": TEXT, "date_expires": {**MOMENT, "type": ["string", "null"]}, "minimum_amount": MONEY, "maximum_amount": MONEY, "date_modified": MOMENT},
        **{key: {**ID, "type": ["integer", "null"]} for key in ("usage_limit", "usage_limit_per_user", "limit_usage_to_x_items")},
        **{key: FLAG for key in ("individual_use", "free_shipping", "exclude_sale_items")},
        **{"email_restrictions": of(SOME), "used_in": of(ID), **{key: of(ID) for key in ("product_ids", "excluded_product_ids", "product_categories", "excluded_product_categories")}},
    },
)
LINE = shape({"id": ID, "name": SOME, "product_id": ID, "quantity": ID, "subtotal": MONEY, "total": MONEY}, {"variation_id": COUNT, "sku": TEXT, "total_tax": MONEY, "taken": COUNT})
REFUND = shape({"id": ID, "date_created": MOMENT, "amount": MONEY}, {"reason": TEXT, "refunded_payment": FLAG, "line_items": of(shape({"id": ID, "total": MONEY, "total_tax": MONEY}, {"quantity": COUNT}))})
ORDER = shape(
    {"id": ID, "status": {"type": "string", "enum": list(STATUSES)}, "date_created": MOMENT, "customer_id": COUNT, "billing": ADDRESS, "line_items": of(LINE)},
    {
        **{"shipping": ADDRESS, "payment_method": TEXT, "payment_method_title": TEXT, "transaction_id": TEXT, "customer_note": TEXT, "date_paid": MOMENT, "date_completed": MOMENT, "date_modified": MOMENT},
        **{"shipping_lines": of(shape({"id": ID, "method_title": SOME, "total": MONEY}, {"method_id": TEXT, "total_tax": MONEY})), "fee_lines": of(shape({"id": ID, "name": SOME, "total": MONEY}, {"total_tax": MONEY}))},
        **{"coupon_lines": of(shape({"id": ID, "code": SOME, "discount": MONEY})), "refunds": of(REFUND), "notes": of(shape({"id": ID, "author": SOME, "date_created": MOMENT, "note": SOME, "customer_note": FLAG}))},
    },
)
STORE = shape({"name": SOME, "url": SOME, "currency": {"type": "string", "pattern": "^[A-Z]{3}$"}}, {"low_stock_amount": COUNT, "tax": shape({"label": SOME, "percent": {"type": "number", "minimum": 0, "maximum": 100}, "on_shipping": FLAG})})
STATE = shape({"store": STORE}, {"categories": of(CATEGORY), "products": of(PRODUCT), "reviews": of(REVIEW), "customers": of(CUSTOMER), "coupons": of(COUPON), "orders": of(ORDER)})


def money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01"), ROUND_HALF_UP))


def due(row: dict[str, Any]) -> Decimal:
    """What a line of an order or a refund comes to, tax included."""
    return Decimal(row["total"]) + Decimal(row.get("total_tax", "0"))


def lines(order: dict[str, Any]) -> list[dict[str, Any]]:
    return [*order["line_items"], *order.get("shipping_lines", []), *order.get("fee_lines", [])]


def total(order: dict[str, Any]) -> Decimal:
    return sum(map(due, lines(order)), Decimal(0))


def refunded(order: dict[str, Any]) -> Decimal:
    return sum((Decimal(refund["amount"]) for refund in order.get("refunds", [])), Decimal(0))


def given_back(order: dict[str, Any], line_id: int) -> tuple[int, Decimal, Decimal]:
    """The units, the price and the tax of a line that were refunded."""
    rows = [row for refund in order.get("refunds", []) for row in refund.get("line_items", []) if row["id"] == line_id]
    return sum(row.get("quantity", 0) for row in rows), sum((Decimal(row["total"]) for row in rows), Decimal(0)), sum((Decimal(row["total_tax"]) for row in rows), Decimal(0))


def kept(order: dict[str, Any], line: dict[str, Any]) -> int:
    """The units of a line that were sold and not refunded."""
    return 0 if order["status"] == "refunded" else line["quantity"] - given_back(order, line["id"])[0]


def by_id(rows: list[dict[str, Any]], what: str, key: str = "id") -> dict[Any, dict[str, Any]]:
    table = {row[key]: row for row in rows}
    if len(table) != len(rows):
        raise ValueError(f"{what}: two have the same {key}")
    return table


def slug(name: str) -> str:
    return re.sub(r"[^\w]+", "-", name.casefold()).strip("-") or "item"


class WooCommerce(App):
    def check_state(self) -> None:
        if wrong := problem(STATE, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = f"{self.today}T00:00:00"
        self.categories, self.products, self.reviews, self.customers, self.coupons, self.orders = (by_id(self.state.get(kind, []), kind) for kind in ("categories", "products", "reviews", "customers", "coupons", "orders"))
        self.check_dates(self.state, "the data")
        for category in self.categories.values():
            above, seen = category, set()
            while parent := above.get("parent", 0):
                if parent not in self.categories or parent in seen:
                    raise ValueError(f"category {category['id']}: there is no category {parent} above it, or it is above itself")
                seen.add(parent)
                above = self.categories[parent]
        by_id(self.state.get("categories", []), "categories", "slug")
        by_id([variation for product in self.products.values() for variation in product.get("variations", [])] + [*self.products.values()], "products and variations")
        by_id([{"slug": product.get("slug", slug(product["name"]))} for product in self.products.values()], "products", "slug")
        for product in self.products.values():
            if wrong := self.wrong_product(product):
                raise ValueError(f"product {product['id']}: {wrong}")
        for review in self.reviews.values():
            if review["product_id"] not in self.products:
                raise ValueError(f"review {review['id']}: there is no product {review['product_id']}")
        by_id([{"email": customer["email"].casefold()} for customer in self.customers.values()], "customers", "email")
        for coupon in self.coupons.values():
            if wrong := self.wrong_coupon(coupon):
                raise ValueError(f"coupon {coupon['id']}: {wrong}")
        for order in self.orders.values():
            self.check_order(order)

    def check_dates(self, value: Any, what: str) -> None:
        """Every time in the data is one of the calendar, and what has happened was before the run."""
        if isinstance(value, list):
            for row in value:
                self.check_dates(row, f"{what} {row['id']}" if isinstance(row, dict) and "id" in row else what)
        elif isinstance(value, dict):
            for key, row in value.items():
                if key.startswith("date_") and row is not None:
                    if key in ("date_modified", "date_paid", "date_completed") and row < value.get("date_created", ""):
                        raise ValueError(f"{what}: {key} is before date_created: {row}")
                    if datetime.fromisoformat(row).isoformat() > self.now and key in ("date_created", "date_modified", "date_paid", "date_completed"):
                        raise ValueError(f"{what}: {key} is after the start of the run's date: {row}")
                else:
                    self.check_dates(row, key if isinstance(row, list) else what)

    def wrong_product(self, product: dict[str, Any]) -> str | None:
        """What contradicts itself in a product or its variations."""
        variations = product.get("variations", [])
        if (product["type"] == "variable") != bool(variations):
            return "the type variable is for a product with variations, and only for one"
        if variations and {"regular_price", "sale_price"} & set(product):
            return "the prices of a variable product are those of its variations"
        if unknown := [key for key in product.get("categories", []) if key not in self.categories]:
            return f"there is no category {unknown}"
        for row in (product, *variations):
            if "sale_price" in row and Decimal(row["sale_price"]) >= Decimal(row.get("regular_price", "0")):
                return f"the sale price {row['sale_price']} must be less than the regular price {row.get('regular_price', '(none)')}"
            if "sale_price" not in row and {"date_on_sale_from", "date_on_sale_to"} & set(row):
                return "the dates of a sale need a sale_price"
            if row.get("date_on_sale_from", "") > row.get("date_on_sale_to", "9"):
                return "the sale ends before it starts"
            if row.get("manage_stock", False) != ("stock_quantity" in row):
                return "stock_quantity is only for a product or variation whose stock is counted: it goes with manage_stock true, and the other way round"
            if row.get("manage_stock") and "stock_status" in row:
                return "stock_status follows from stock_quantity when manage_stock is true, and cannot be set"
            others = [one.get("sku", "").casefold() for other in self.products.values() if other["status"] != "trash" for one in (other, *other.get("variations", [])) if one["id"] != row["id"]]
            if product["status"] != "trash" and row.get("sku") and row["sku"].casefold() in others:
                return f"Invalid or duplicated SKU: {row['sku']}"
        return None

    def wrong_coupon(self, coupon: dict[str, Any]) -> str | None:
        """What contradicts itself in a coupon."""
        if coupon["code"] != coupon["code"].strip():
            return "the code has spaces around it"
        if unknown := [key for key in coupon.get("used_in", []) if key not in self.orders]:
            return f"used_in: there is no order {unknown}"
        if any(other["code"].casefold() == coupon["code"].casefold() and other["id"] != coupon["id"] and other.get("status") != "trash" for other in self.coupons.values()):
            return f"The coupon code already exists: {coupon['code']}"
        if coupon["discount_type"] == "percent" and Decimal(coupon["amount"]) > 100:
            return "a percentage cannot be over 100"
        low, high = (Decimal(coupon.get(key, "0")) for key in ("minimum_amount", "maximum_amount"))
        if high and low > high:
            return "The minimum spend must be less than or equal to the maximum spend"
        products = {key for product in self.products.values() for key in (product["id"], *(one["id"] for one in product.get("variations", [])))}
        for key, known in {"product_ids": products, "excluded_product_ids": products, "product_categories": self.categories, "excluded_product_categories": self.categories}.items():
            if unknown := [one for one in coupon.get(key, []) if one not in known]:
                return f"{key}: there is no {unknown}"
        return None

    def check_order(self, order: dict[str, Any]) -> None:
        what, rows = f"order {order['id']}", by_id(lines(order), f"order {order['id']}: lines")
        if order["customer_id"] and order["customer_id"] not in self.customers:
            raise ValueError(f"{what}: there is no customer {order['customer_id']}")
        for line in order["line_items"]:
            variations = [one["id"] for one in self.products.get(line["product_id"], {}).get("variations", [])]
            if line["product_id"] in self.products and (line.get("variation_id") or None) not in (variations or [None]):
                raise ValueError(f"{what}: product {line['product_id']} has no variation {line.get('variation_id', '(none given)')}")
        discount = sum((Decimal(line["subtotal"]) - Decimal(line["total"]) for line in order["line_items"]), Decimal(0))
        if discount < 0 or sum(Decimal(one["discount"]) for one in order.get("coupon_lines", [])) != discount:
            raise ValueError(f"{what}: the discounts of its coupons must be its lines' subtotals less their totals")
        for refund in order.get("refunds", []):
            if any(row["id"] not in rows for row in refund.get("line_items", [])) or sum(map(due, refund.get("line_items", [])), Decimal(0)) > Decimal(refund["amount"]):
                raise ValueError(f"{what}: refund {refund['id']} has a line that is not the order's, or lines of more than its amount")
            if Decimal(refund["amount"]) == 0 or refund["date_created"] < order["date_created"] or refund.get("refunded_payment") and order.get("payment_method", "") in ("", *OFFLINE):
                raise ValueError(f"{what}: refund {refund['id']} is of 0, or before the order, or returned through a payment method that cannot")
        paid, status = "date_paid" in order, order["status"]
        if not paid and (order.get("refunds") or status == "completed" or status == "processing" and order.get("payment_method") != "cod"):
            raise ValueError(f"{what}: it has refunds or is {status}, but has no date_paid")
        for key, line in rows.items():
            if Decimal(line.get("total_tax", "0")) > Decimal(line["total"]):
                raise ValueError(f"{what}: line {key} has more tax than price")
            if line.get("taken") and status not in (*TAKING, "refunded"):
                raise ValueError(f"{what}: it is {status}, and so holds nothing of the stock")
            units, price, tax = given_back(order, key)
            if units > line.get("quantity", 1) or price > Decimal(line["total"]) or tax > Decimal(line.get("total_tax", "0")) or line.get("taken", 0) > line.get("quantity", 1) - units:
                raise ValueError(f"{what}: more of line {key} is refunded or taken from the stock than was bought")
        if refunded(order) > total(order) or (order["status"] == "refunded") != (0 < total(order) == refunded(order)):
            raise ValueError(f"{what}: it is {order['status']}, and {money(refunded(order))} of {money(total(order))} is refunded")
        if status == "completed" and "date_completed" not in order or "date_completed" in order and status not in ("completed", "refunded"):
            raise ValueError(f"{what}: date_completed is for an order that is completed, or was when it was refunded")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """An optional argument left empty counts as not given."""
        needed = tool["inputSchema"].get("required", [])
        return {key: value for key, value in arguments.items() if key in needed or value not in (None, []) and not (isinstance(value, str) and problem(SOME, value, key, {}))}

    # What all tools share.

    def find(self, kind: str, key: int) -> dict[str, Any]:
        if (row := getattr(self, kind).get(key)) is None:
            raise ToolError(f"WooCommerce API error: Invalid ID. There is no {kind[:-1]} {key}.")
        return row

    def new_id(self) -> int:
        lists = [self.categories, self.customers, self.coupons, self.orders, *({row["id"]: row} for product in self.products.values() for row in (product, *product.get("variations", [])))]
        lists += [{row["id"]: row} for order in self.orders.values() for row in [*lines(order), *order.get("refunds", []), *order.get("notes", [])]]
        while any((key := 100_000 + self.new_number()) in one for one in lists):
            pass
        return key

    def paged(self, rows: list[dict[str, Any]], page: int, per_page: int) -> dict[str, Any]:
        return {"total": len(rows), "total_pages": -(-len(rows) // per_page), "page": page, "items": rows[(page - 1) * per_page:page * per_page]}

    def moment(self, text: str, what: str) -> str:
        """A date, its midnight, or a time as the shop writes it."""
        try:
            if not re.fullmatch(r"20\d\d-\d\d-\d\d(T\d\d:\d\d(:\d\d)?)?", text, re.ASCII):
                raise ValueError
            return datetime.fromisoformat(text).isoformat()
        except ValueError:
            raise ToolError(f"{what} must be a date, 2026-03-31, or a time in the shop's time zone, 2026-03-31T18:00:00, not {json.dumps(text, ensure_ascii=False)}") from None

    # Products.

    def on_sale(self, row: dict[str, Any]) -> bool:
        return "sale_price" in row and row.get("date_on_sale_from", "") <= self.now <= row.get("date_on_sale_to", "9")

    def price(self, row: dict[str, Any]) -> str:
        """The price today; of a variable product the lowest."""
        if row.get("variations"):
            return min(map(self.price, row["variations"]), key=Decimal)
        return row["sale_price"] if self.on_sale(row) else row.get("regular_price", "")

    def stock_status(self, row: dict[str, Any], product: dict[str, Any] | None = None) -> str:
        """Of a product, or of a variation of ``product``, which may share its stock."""
        if row.get("variations"):
            statuses = {self.stock_status(one, row) for one in row["variations"]}
            return next(status for status in ("instock", "onbackorder", "outofstock") if status in statuses)
        if product and product.get("manage_stock") and not row.get("manage_stock"):
            row = product
        if row.get("manage_stock"):
            return "instock" if row["stock_quantity"] > 0 else "outofstock" if row.get("backorders", "no") == "no" else "onbackorder"
        return row.get("stock_status", "instock")

    def units_sold(self) -> Counter[int]:
        """The units sold and not refunded of each product and variation."""
        sold: Counter[int] = Counter()
        for order in self.orders.values():
            for line in order["line_items"] if order["status"] in SOLD else ():
                for key in {line["product_id"], line.get("variation_id") or line["product_id"]}:
                    sold[key] += kept(order, line)
        return sold

    def shown_offer(self, row: dict[str, Any], product: dict[str, Any] | None = None) -> dict[str, Any]:
        """What a product and a variation, of ``product``, have in common."""
        shares = product is not None and product.get("manage_stock", False) and not row.get("manage_stock")
        counted = product if shares else row
        return {
            **{"id": row["id"], "sku": row.get("sku", ""), "price": self.price(row), "regular_price": row.get("regular_price", ""), "sale_price": row.get("sale_price", "")},
            **{"date_on_sale_from": row.get("date_on_sale_from"), "date_on_sale_to": row.get("date_on_sale_to"), "on_sale": any(map(self.on_sale, [row, *row.get("variations", [])]))},
            **{"manage_stock": "parent" if shares else row.get("manage_stock", False), "stock_quantity": counted.get("stock_quantity"), "stock_status": self.stock_status(row, product)},
            **{"backorders": counted.get("backorders", "no"), "low_stock_amount": counted.get("low_stock_amount"), "weight": row.get("weight", "")},
        }

    def shown_product(self, product: dict[str, Any], whole: bool = True) -> dict[str, Any]:
        ratings = [review["rating"] for review in self.reviews.values() if review["product_id"] == product["id"] and review["status"] == "approved" and review["rating"]]
        name = product.get("slug", slug(product["name"]))
        return {
            **{"id": product["id"], "name": product["name"], "slug": name, "permalink": f"{self.state['store']['url'].rstrip('/')}/product/{name}/", "type": product["type"], "status": product["status"]},
            **{key: value for key, value in self.shown_offer(product).items() if key != "id"},
            **{"featured": product.get("featured", False), "catalog_visibility": product.get("catalog_visibility", "visible"), "tax_status": product.get("tax_status", "taxable")},
            **{"total_sales": self.units_sold()[product["id"]], "average_rating": money(Decimal(sum(ratings)) / len(ratings)) if ratings else "0.00", "rating_count": len(ratings)},
            **{"categories": [{key: self.categories[one][key] for key in ("id", "name", "slug")} for one in product.get("categories", [])], "variations": [one["id"] for one in product.get("variations", [])]},
            **{"date_created": product["date_created"], "date_modified": product.get("date_modified", product["date_created"]), "short_description": product.get("short_description", "")},
            **({"description": product.get("description", ""), "images": product.get("images", [])} if whole else {}),
        }

    def within(self, category_id: int) -> set[int]:
        """A category and all those in it."""
        inside = {category_id}
        while more := {key for key, row in self.categories.items() if row.get("parent", 0) in inside} - inside:
            inside |= more
        return inside

    def woo_products_list(self, perPage: int = 10, page: int = 1, search: str | None = None, status: str | None = None, category: str | None = None, sku: str | None = None, featured: bool | None = None, onSale: bool | None = None, minPrice: str | None = None, maxPrice: str | None = None, stockStatus: str | None = None, orderby: str | None = None, order: str = "desc") -> dict[str, Any]:
        if search is not None and not terms(search):
            raise ToolError("search must have a letter or a digit")
        if category is not None and (not category.strip().isdecimal() or int(category) not in self.categories):
            raise ToolError(f"category must be the ID of a category, not {json.dumps(category, ensure_ascii=False)}. woo_products_categories_list gives the IDs")
        for name, value in {"minPrice": minPrice, "maxPrice": maxPrice}.items():
            if value is not None and problem(MONEY, value, name, {}):
                raise ToolError(f"{name} must be a price such as \"12.50\", not {json.dumps(value, ensure_ascii=False)}")
        inside, found = self.within(int(category)) if category else set(), []
        for product in self.products.values():
            offers, price = [product, *product.get("variations", [])], self.price(product)
            if (
                (product["status"] == "trash" or status not in (None, product["status"]) or category and not inside & set(product.get("categories", [])))
                or (sku is not None and sku.strip().casefold() not in [offer.get("sku", "").casefold() for offer in offers] or featured not in (None, product.get("featured", False)))
                or (onSale is not None and onSale != any(map(self.on_sale, offers)) or stockStatus not in (None, self.stock_status(product)))
                or (minPrice and (not price or Decimal(price) < Decimal(minPrice)) or maxPrice and (not price or Decimal(price) > Decimal(maxPrice)))
            ):
                continue
            texts = [product["name"], *(offer.get("sku", "") for offer in offers), product.get("short_description", ""), product.get("description", ""), *(one["option"] for offer in offers[1:] for one in offer["attributes"])]
            fit = (hits(search, *texts), hits(search, product["name"])) if search else (0, 0)
            if not search or fit[0]:
                found.append((fit, product))
        if search and orderby:
            found = [(fit, product) for fit, product in found if fit[0] == max(row[0][0] for row in found)]
        sold, products = self.units_sold(), [product for _, product in found]
        keys = {
            **{"date": lambda row: (row["date_created"], row["id"]), "id": lambda row: row["id"], "title": lambda row: row["name"].casefold(), "price": lambda row: Decimal(self.price(row) or 0)},
            **{"popularity": lambda row: sold[row["id"]], "rating": lambda row: Decimal(self.shown_product(row)["average_rating"])},
        }
        if search and not orderby:
            products = [product for _, product in sorted(found, key=lambda row: row[0], reverse=True)]
        else:
            products.sort(key=keys[orderby or "date"], reverse=order == "desc")
        return self.paged([self.shown_product(product, whole=False) for product in products], page, perPage)

    def woo_products_get(self, productId: int) -> dict[str, Any]:
        return self.shown_product(self.find("products", productId))

    def with_changes(self, product: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
        """The product as ``data`` changes it, when that contradicts nothing."""
        new, data = {**product}, {**data}
        if new["type"] == "variable" and (wrong := {"regular_price", "sale_price", "date_on_sale_from", "date_on_sale_to"} & set(data)):
            raise ToolError(f"{', '.join(sorted(wrong))}: the prices of a variable product are those of its variations, which these tools cannot change")
        if "categories" in data:
            data["categories"] = list(dict.fromkeys(one["id"] for one in data["categories"]))
        for key in ("date_on_sale_from", "date_on_sale_to"):
            if data.get(key):
                data[key] = self.moment(data[key], key)
        if data.get("manage_stock"):
            new.pop("stock_status", None)
            new.setdefault("stock_quantity", 0)
        elif data.get("manage_stock") is False:
            new.pop("stock_quantity", None)
        new |= data
        if not new.get("sale_price"):
            new = {key: value for key, value in new.items() if key not in ("sale_price", "date_on_sale_from", "date_on_sale_to") or key in data and value}
        new = {key: value for key, value in new.items() if key not in ("sku", "sale_price", "regular_price", "date_on_sale_from", "date_on_sale_to") or value}
        if wrong := self.wrong_product(new):
            raise ToolError(f"WooCommerce API error: {wrong}")
        return new | {"date_modified": self.now}

    def woo_products_create(self, productData: dict[str, Any]) -> dict[str, Any]:
        product = self.with_changes({"id": self.new_id(), "type": "simple", "status": "publish", "date_created": self.now}, productData)
        taken, name = {row.get("slug", slug(row["name"])) for row in self.products.values()}, slug(product["name"])
        name = next(one for number in range(1, len(taken) + 2) if (one := name if number == 1 else f"{name}-{number}") not in taken)
        if name != slug(product["name"]):
            product["slug"] = name
        self.state.setdefault("products", []).append(product)
        self.products[product["id"]] = product
        return self.shown_product(product)

    def woo_products_update(self, productId: int, productData: dict[str, Any]) -> dict[str, Any]:
        new = self.with_changes(product := self.find("products", productId), productData)
        if new["name"] != product["name"]:
            new["slug"] = product.get("slug", slug(product["name"]))
        held = [(order, line, self.taken(order, line)) for order in self.orders.values() for line in order["line_items"] if line["product_id"] == productId]
        product.clear()
        product.update(new)
        # What orders have taken of the stock so far stays so when it starts or stops being counted.
        for order, line, units in held:
            self.hold(order, line, units)
        return self.shown_product(product)

    def woo_products_delete(self, productId: int, force: bool = False) -> dict[str, Any]:
        product = self.find("products", productId)
        if force and (kept := [review["id"] for review in self.reviews.values() if review["product_id"] == productId] + [coupon["code"] for coupon in self.coupons.values() if {productId, *(one["id"] for one in product.get("variations", []))} & {*coupon.get("product_ids", []), *coupon.get("excluded_product_ids", [])}]):
            raise ToolError(f"Product {productId} cannot be deleted for good: it has reviews or coupons of its own: {kept}. Without force it goes to the trash")
        if not force and product["status"] == "trash":
            raise ToolError(f"Product {productId} is in the trash already")
        if force:
            self.state["products"].remove(product)
        else:
            product |= {"status": "trash", "date_modified": self.now}
        return {"deleted": "permanently" if force else "moved to the trash", **{key: product[key] for key in ("id", "name", "status")}}

    def woo_products_variations_list(self, productId: int, perPage: int = 10, page: int = 1) -> dict[str, Any]:
        product, sold = self.find("products", productId), self.units_sold()
        return self.paged([{**self.shown_offer(one, product), "attributes": one["attributes"], "total_sales": sold[one["id"]]} for one in product.get("variations", [])], page, perPage)

    def shown_category(self, category: dict[str, Any]) -> dict[str, Any]:
        inside = self.within(category["id"])
        count = sum(product["status"] == "publish" and bool(inside & set(product.get("categories", []))) for product in self.products.values())
        return {"parent": 0, "description": "", "display": "default", **category, "count": count}

    def woo_products_categories_list(self, perPage: int = 10, page: int = 1, search: str | None = None, parent: int | None = None, hideEmpty: bool = False) -> dict[str, Any]:
        if search is not None and not terms(search):
            raise ToolError("search must have a letter or a digit")
        rows = [(hits(search, row["name"], row.get("description", "")) if search else 0, self.shown_category(row)) for row in self.categories.values()]
        most = max((fit for fit, _ in rows), default=0)
        rows = [row for fit, row in rows if (fit == most and fit or not search) and parent in (None, row["parent"]) and (row["count"] or not hideEmpty)]
        return self.paged(sorted(rows, key=lambda row: row["name"].casefold()), page, perPage)

    def woo_products_categories_create(self, categoryData: dict[str, Any]) -> dict[str, Any]:
        category = {"id": self.new_id(), "slug": slug(categoryData["name"]), **categoryData}
        if category.get("parent", 0) and category["parent"] not in self.categories:
            raise ToolError(f"There is no category {category['parent']} to be the parent")
        if any(row["slug"] == category["slug"] or (row["name"].casefold(), row.get("parent", 0)) == (category["name"].casefold(), category.get("parent", 0)) for row in self.categories.values()):
            raise ToolError("WooCommerce API error: A term with the name or slug provided already exists. Give another name, or another slug.")
        self.state.setdefault("categories", []).append(category)
        return self.shown_category(category)

    def woo_products_reviews_list(self, productId: int | None = None, perPage: int = 10, page: int = 1, status: str = "approved") -> dict[str, Any]:
        if productId is not None:
            self.find("products", productId)
        rows = [row for row in self.reviews.values() if productId in (None, row["product_id"]) and (row["status"] == status or status == "all" and row["status"] in ("approved", "hold"))]
        return self.paged([{**row, "product_name": self.products[row["product_id"]]["name"]} for row in sorted(rows, key=lambda row: (row["date_created"], row["id"]), reverse=True)], page, perPage)

    # Orders.

    def shown_order(self, order: dict[str, Any], whole: bool = True) -> dict[str, Any]:
        def added(rows: list[dict[str, Any]], key: str) -> str:
            return money(sum((Decimal(row.get(key, "0")) for row in rows), Decimal(0)))

        items, shipping, fees = order["line_items"], order.get("shipping_lines", []), order.get("fee_lines", [])
        bought = [{**{key: value for key, value in line.items() if key != "taken"}, "total_tax": line.get("total_tax", "0.00"), "price": money(Decimal(line["total"]) / line["quantity"])} for line in items]
        return {
            **{"id": order["id"], "number": str(order["id"]), "status": order["status"], "currency": self.state["store"]["currency"], "date_created": order["date_created"], "date_modified": order.get("date_modified", order["date_created"])},
            **{"date_paid": order.get("date_paid"), "date_completed": order.get("date_completed"), "customer_id": order["customer_id"], "customer_note": order.get("customer_note", "")},
            **{"billing": order["billing"], "shipping": order.get("shipping", {}), "payment_method": order.get("payment_method", ""), "payment_method_title": order.get("payment_method_title", ""), "transaction_id": order.get("transaction_id", "")},
            **{"line_items": bought, "shipping_lines": shipping, "fee_lines": fees, "coupon_lines": order.get("coupon_lines", [])},
            **{"discount_total": money(sum((Decimal(line["subtotal"]) - Decimal(line["total"]) for line in items), Decimal(0))), "shipping_total": added(shipping, "total")},
            **{"total_tax": added(lines(order), "total_tax"), "total": money(total(order)), "refunds": order.get("refunds", []), "total_refunded": money(refunded(order))},
            **({"notes": order.get("notes", [])} if whole else {}),
        }

    def woo_orders_list(self, perPage: int = 10, page: int = 1, status: list[str] | None = None, customer: int | None = None, product: int | None = None, dateAfter: str = "", dateBefore: str = "", orderby: str = "date", order: str = "desc") -> dict[str, Any]:
        after, before = (self.moment(text, name) if text else "" for name, text in (("dateAfter", dateAfter), ("dateBefore", dateBefore)))
        rows = [
            row for row in self.orders.values()
            if (status is None or row["status"] in status) and customer in (None, row["customer_id"])
            and (product is None or any(product in (line["product_id"], line.get("variation_id")) for line in row["line_items"]))
            and (not after or row["date_created"] >= after) and (not before or row["date_created"] < before)
        ]
        rows.sort(key=lambda row: (row["date_created"] if orderby == "date" else "", row["id"]), reverse=order == "desc")
        return self.paged([self.shown_order(row, whole=False) for row in rows], page, perPage)

    def woo_orders_get(self, orderId: int) -> dict[str, Any]:
        return self.shown_order(self.find("orders", orderId))

    def offer(self, line: dict[str, Any]) -> dict[str, Any] | None:
        """What holds the stock of a line: its variation, or else its product; None when it holds none, or is gone."""
        product = self.products.get(line["product_id"], {})
        variation = next((one for one in product.get("variations", []) if one["id"] == line.get("variation_id")), {})
        return next((row for row in (variation, product) if row.get("manage_stock")), None)

    def taken(self, order: dict[str, Any], line: dict[str, Any]) -> int:
        return line.get("taken", line["quantity"] - given_back(order, line["id"])[0] if order["status"] in TAKING and self.offer(line) else 0)

    def hold(self, order: dict[str, Any], line: dict[str, Any], units: int) -> None:
        """Set what a line has taken, written only when the order's status does not say it already, or can no longer change."""
        if "taken" in line or order["status"] != "refunded" and self.taken(order, line) != units:
            line["taken"] = units

    def move(self, order: dict[str, Any], status: str, method: str) -> None:
        """Give an order, paid by ``method``, a status, with what that does to the stock and its dates."""
        # An order that has taken its stock keeps it: what is counted only since then is not taken later.
        keeps = status == "refunded" or status in TAKING and order["status"] in TAKING
        wanted = {
            line["id"]: self.taken(order, line) if keeps else line["quantity"] - given_back(order, line["id"])[0] if status in TAKING and self.offer(line) else 0
            for line in order["line_items"]
        }
        needs: defaultdict[int, int] = defaultdict(int)
        rows = {row["id"]: row for line in order["line_items"] if (row := self.offer(line))}
        for line in order["line_items"]:
            if row := self.offer(line):
                needs[row["id"]] += wanted[line["id"]] - self.taken(order, line)
        for key, units in needs.items():
            if units > 0 and units > rows[key]["stock_quantity"] and rows[key].get("backorders", "no") == "no":
                name = next(line["name"] for line in order["line_items"] if self.offer(line) is rows[key])
                raise ToolError(f"Not enough stock of {name}: the order needs {units} and there are {rows[key]['stock_quantity']}. Nothing was changed.")
        for key, units in needs.items():
            rows[key]["stock_quantity"] -= units
        order |= {"status": status, "date_modified": self.now}
        for line in order["line_items"]:
            self.hold(order, line, wanted[line["id"]])
        if status == "completed" or status == "processing" and method != "cod":
            order.setdefault("date_paid", self.now)
        if status == "completed":
            order["date_completed"] = self.now
        elif status != "refunded":
            order.pop("date_completed", None)

    def new_line(self, asked: dict[str, Any], tax: Decimal) -> dict[str, Any]:
        product = self.products.get(asked["product_id"])
        if product is None or product["status"] == "trash":
            raise ToolError(f"There is no product {asked['product_id']}")
        offer, variations = product, {one["id"]: one for one in product.get("variations", [])}
        if variations or asked.get("variation_id"):
            if (offer := variations.get(asked.get("variation_id"))) is None:
                raise ToolError(f"{product['name']} is sold in variations: give variation_id, one of {sorted(variations)}" if variations else f"{product['name']} has no variations")
        if not (price := self.price(offer)):
            raise ToolError(f"{product['name']} has no price, and cannot be sold")
        if not offer.get("manage_stock") and not product.get("manage_stock") and self.stock_status(offer) == "outofstock":
            raise ToolError(f"{product['name']} is out of stock")
        amount = Decimal(price) * asked["quantity"]
        name = " - ".join([product["name"], *([", ".join(one["option"] for one in offer["attributes"])] if variations else [])])
        return {
            **{"id": self.new_id(), "name": name, "product_id": product["id"], "variation_id": asked.get("variation_id") or 0, "quantity": asked["quantity"], "sku": offer.get("sku", "")},
            **{"subtotal": money(amount), "total": money(amount), "total_tax": money(amount * tax if product.get("tax_status", "taxable") == "taxable" else Decimal(0))},
        }

    def woo_orders_create(self, orderData: dict[str, Any]) -> dict[str, Any]:
        data = {**orderData}
        paid, status = data.pop("set_paid", False), data.pop("status", "pending")
        if status == "refunded":
            raise ToolError("A new order cannot be refunded")
        if customer := data.get("customer_id"):
            known = self.find("customers", customer)
            for key in ("billing", "shipping"):
                data[key] = data.get(key) or {**known.get(key, {})}
        rule = self.state["store"].get("tax", {"percent": 0, "on_shipping": False})
        tax = Decimal(str(rule["percent"])) / 100
        items = [self.new_line(line, tax) for line in data.pop("line_items")]
        for kind, rate in (("shipping_lines", tax if rule["on_shipping"] else Decimal(0)), ("fee_lines", tax)):
            if kind in data:
                data[kind] = [{"id": self.new_id(), **line, "total": money(Decimal(line["total"])), "total_tax": money(Decimal(line["total"]) * rate)} for line in data[kind]]
        order = {"id": self.new_id(), "status": "pending", "date_created": self.now, "customer_id": 0, "billing": {}, **data, "line_items": items}
        if (status := "processing" if paid and status == "pending" else status) != "pending":
            self.move(order, status, order.get("payment_method", ""))
        if paid:
            order.setdefault("date_paid", self.now)
        self.state.setdefault("orders", []).append(order)
        return self.shown_order(order)

    def woo_orders_update(self, orderId: int, orderData: dict[str, Any]) -> dict[str, Any]:
        order, data = self.find("orders", orderId), {**orderData}
        status = data.pop("status", order["status"])
        if paid := data.pop("set_paid", False):
            if "date_paid" in order:
                raise ToolError(f"Order {orderId} was paid already, on {order['date_paid']}")
            if "status" not in orderData and status in ("pending", "on-hold", "failed", "cancelled"):
                status = "processing"
        if data.get("customer_id"):
            self.find("customers", data["customer_id"])
        method = data.get("payment_method", order.get("payment_method", ""))
        if method in ("", *OFFLINE) and any(refund.get("refunded_payment") for refund in order.get("refunds", [])):
            raise ToolError(f"Order {orderId} has a refund returned through its payment method, which cannot become {method or 'none'}")
        if status != order["status"]:
            left = total(order) - refunded(order)
            if order["status"] == "refunded":
                raise ToolError(f"Order {orderId} is refunded, and its status cannot be changed")
            if status == "refunded" and ("date_paid" not in order or not left):
                raise ToolError(f"Order {orderId} has nothing to refund: it was not paid, or came to nothing")
            self.move(order, status, method)
            if status == "refunded":
                order.setdefault("refunds", []).append({"id": self.new_id(), "date_created": self.now, "amount": money(left), "reason": "Order fully refunded.", "refunded_payment": False})
        if paid or status in ("processing", "completed") and method != "cod":
            order.setdefault("date_paid", self.now)
        for key in ("billing", "shipping"):
            if key in data:
                data[key] = {**order.get(key, {}), **data[key]}
        order |= {**data, "date_modified": self.now}
        return self.shown_order(order)

    def woo_orders_notes_create(self, orderId: int, note: str, customerNote: bool = False) -> dict[str, Any]:
        if problem(SOME, note, "note", {}):
            raise ToolError("note must not be empty")
        row = {"id": self.new_id(), "author": self.state["store"]["name"], "date_created": self.now, "note": note, "customer_note": customerNote}
        self.find("orders", orderId).setdefault("notes", []).append(row)
        return row

    def refund_line(self, order: dict[str, Any], asked: dict[str, Any]) -> dict[str, Any]:
        """What is refunded of one line."""
        line = next((line for line in lines(order) if line["id"] == asked["id"]), None)
        if line is None:
            raise ToolError(f"Line item {asked['id']} is not in the order. Its lines: {', '.join(str(line['id']) for line in lines(order))}")
        units, price, tax = given_back(order, line["id"])
        bought, quantity = line.get("quantity", 1), asked.get("quantity", 0)
        if quantity > bought - units:
            raise ToolError(f"The requested quantity exceeds the line's remaining refundable quantity: {bought - units} of line {line['id']}")
        price_left, tax_left = Decimal(line["total"]) - price, Decimal(line.get("total_tax", "0")) - tax
        if "refund_total" in asked:
            if (amount := Decimal(asked["refund_total"])) > price_left + tax_left or not amount:
                raise ToolError(f"refund_total must be more than 0 and at most what is left of line {line['id']}, {money(price_left + tax_left)} with its tax")
            tax_part = Decimal(money(amount * tax_left / (price_left + tax_left)))
            price_part = amount - tax_part
            if price_part > price_left:
                price_part, tax_part = price_left, amount - price_left
        elif not quantity:
            raise ToolError(f"Line {line['id']} needs a quantity of 1 or more, or a refund_total")
        elif quantity == bought - units:
            price_part, tax_part = price_left, tax_left
        else:
            price_part, tax_part = (min(left, Decimal(money(Decimal(whole) * quantity / bought))) for left, whole in ((price_left, line["total"]), (tax_left, line.get("total_tax", "0"))))
        return {"id": line["id"], "quantity": quantity, "total": money(price_part), "total_tax": money(tax_part)}

    def woo_orders_refunds_create(self, orderId: int, amount: str | None = None, reason: str = "", refundPayment: bool = False, lineItems: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        order = self.find("orders", orderId)
        left = total(order) - refunded(order)
        if "date_paid" not in order:
            raise ToolError(f"Order {orderId} is {order['status']} and was not paid, so there is nothing to refund")
        if not left:
            raise ToolError(f"Order {orderId} has already been fully refunded")
        if len({row["id"] for row in lineItems or []}) != len(lineItems or []):
            raise ToolError("A line item appears more than once")
        rows = [self.refund_line(order, row) for row in lineItems or []]
        least = sum(map(due, rows), Decimal(0))
        if amount is not None and problem(MONEY, amount, "amount", {}):
            raise ToolError(f"amount must be a sum such as \"12.50\", not {json.dumps(amount, ensure_ascii=False)}")
        money_back = least if amount is None else Decimal(amount)
        if not money_back or not least <= money_back <= left:
            raise ToolError(f"Invalid refund amount: give an amount of at least {money(max(least, Decimal('0.01')))}, what the lines come to, and at most {money(left)}, what is left of the order, or lineItems to refund")
        if refundPayment and order.get("payment_method", "") in ("", *OFFLINE):
            raise ToolError(f"The payment method of this order, {order.get('payment_method_title') or order.get('payment_method') or 'none'}, does not support automatic refunds. Without refundPayment the refund is only recorded, and the owner returns the money")
        held = {line["id"]: self.taken(order, line) for line in order["line_items"]}
        refund = {"id": self.new_id(), "date_created": self.now, "amount": money(money_back), "reason": reason, "refunded_payment": refundPayment, "line_items": rows}
        order.setdefault("refunds", []).append(refund)
        order |= {"date_modified": self.now, **({"status": "refunded"} if money_back == left else {})}
        for line in order["line_items"]:
            back = min(held[line["id"]], next((row["quantity"] for row in rows if row["id"] == line["id"]), 0))
            self.hold(order, line, held[line["id"]] - back)
            if offer := self.offer(line):
                offer["stock_quantity"] += back
        told = "The money was returned through the payment method." if refundPayment else "Only recorded: the owner still has to return the money to the customer."
        return {**refund, "order_status": order["status"], "left_to_refund": money(left - money_back), "message": told}

    # Customers.

    def shown_customer(self, customer: dict[str, Any]) -> dict[str, Any]:
        paying = any(order["customer_id"] == customer["id"] and "date_paid" in order for order in self.orders.values())
        return {"role": "customer", "username": "", "billing": {}, "shipping": {}, "date_modified": customer["date_created"], **customer, "is_paying_customer": paying}

    def woo_customers_list(self, perPage: int = 10, page: int = 1, search: str | None = None, email: str | None = None, role: str = "customer", orderby: str = "name", order: str = "asc") -> dict[str, Any]:
        if search is not None and not terms(search):
            raise ToolError("search must have a letter or a digit")
        rows = [self.shown_customer(row) for row in self.customers.values()]
        rows = [row for row in rows if role in ("all", row["role"]) and (email is None or row["email"].casefold() == email.strip().casefold())]
        if search:
            fits = [hits(search, row["first_name"], row["last_name"], row["email"], row["username"], *(value for key in ("billing", "shipping") for value in row[key].values())) for row in rows]
            rows = [row for fit, row in zip(fits, rows) if fit and fit == max(fits)]
        keys = {"id": lambda row: row["id"], "name": lambda row: (row["first_name"].casefold(), row["last_name"].casefold(), row["id"]), "registered_date": lambda row: (row["date_created"], row["id"])}
        found = self.paged(sorted(rows, key=keys[orderby], reverse=order == "desc"), page, perPage)
        return found if rows else {**found, "message": "Guests, who bought without an account, are not customers here: their orders are in woo_orders_list, with customer 0."}

    def woo_customers_get(self, customerId: int) -> dict[str, Any]:
        return self.shown_customer(self.find("customers", customerId))

    def woo_customers_update(self, customerId: int, customerData: dict[str, Any]) -> dict[str, Any]:
        customer, data = self.find("customers", customerId), {**customerData}
        if "email" in data and any(row["email"].casefold() == data["email"].casefold() and row is not customer for row in self.customers.values()):
            raise ToolError("WooCommerce API error: Email address is invalid or belongs to another customer.")
        for key in ("billing", "shipping"):
            if key in data:
                data[key] = {**customer.get(key, {}), **data[key]}
        customer |= {**data, "date_modified": self.now}
        return self.shown_customer(customer)

    # Coupons.

    def used_in(self, coupon: dict[str, Any]) -> list[int]:
        """The orders a coupon was used in, by its code unless the coupon says so itself."""
        return coupon.get("used_in", [key for key, order in self.orders.items() if coupon["code"].casefold() in [line["code"].casefold() for line in order.get("coupon_lines", [])]])

    def shown_coupon(self, coupon: dict[str, Any]) -> dict[str, Any]:
        used = [self.orders[key] for key in self.used_in(coupon) if self.orders[key]["status"] not in ("cancelled", "failed")]
        empty = {
            **{"description": "", "date_expires": None, "individual_use": False, "product_ids": [], "excluded_product_ids": [], "usage_limit": None, "usage_limit_per_user": None, "limit_usage_to_x_items": None},
            **{"free_shipping": False, "product_categories": [], "excluded_product_categories": [], "exclude_sale_items": False, "minimum_amount": "0.00", "maximum_amount": "0.00", "email_restrictions": []},
        }
        return {**empty, **{key: value for key, value in coupon.items() if key != "used_in"}, "usage_count": len(used), "used_by": [str(order["customer_id"] or order["billing"].get("email", "")) for order in used]}

    def woo_coupons_list(self, perPage: int = 10, page: int = 1, search: str | None = None, code: str | None = None) -> dict[str, Any]:
        if search is not None and not terms(search):
            raise ToolError("search must have a letter or a digit")
        rows = [row for row in self.coupons.values() if row.get("status") != "trash" and (code is None or row["code"].casefold() == code.strip().casefold())]
        if search:
            fits = [hits(search, row["code"], row.get("description", "")) or int(search.strip().casefold() in row["code"].casefold()) for row in rows]
            rows = [row for fit, row in zip(fits, rows) if fit and fit == max(fits)]
        return self.paged([self.shown_coupon(row) for row in sorted(rows, key=lambda row: (row["date_created"], row["id"]), reverse=True)], page, perPage)

    def changed_coupon(self, coupon: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
        new = {**coupon, **data}
        new["code"] = new["code"].strip()
        if "date_expires" in data:
            new["date_expires"] = self.moment(data["date_expires"], "date_expires") if (data["date_expires"] or "").strip() else None
        if wrong := self.wrong_coupon(new):
            raise ToolError(f"WooCommerce API error: {wrong}")
        return new | {"date_modified": self.now}

    def woo_coupons_create(self, couponData: dict[str, Any]) -> dict[str, Any]:
        coupon = self.changed_coupon({"id": self.new_id(), "date_created": self.now}, couponData)
        if self.used_in(coupon):
            coupon["used_in"] = []
        self.state.setdefault("coupons", []).append(coupon)
        return self.shown_coupon(coupon)

    def woo_coupons_update(self, couponId: int, couponData: dict[str, Any]) -> dict[str, Any]:
        coupon = self.find("coupons", couponId)
        if coupon.get("status") == "trash":
            raise ToolError(f"Coupon {couponId} is in the trash")
        used, new = self.used_in(coupon), self.changed_coupon(coupon, couponData)
        if self.used_in(new) != used:
            new["used_in"] = used
        coupon |= new
        return self.shown_coupon(coupon)

    def woo_coupons_delete(self, couponId: int, force: bool = True) -> dict[str, Any]:
        coupon = self.find("coupons", couponId)
        if force:
            self.state["coupons"].remove(coupon)
        elif coupon.get("status") == "trash":
            raise ToolError(f"Coupon {couponId} is in the trash already")
        else:
            coupon |= {"status": "trash", "date_modified": self.now}
        return {"deleted": "permanently" if force else "moved to the trash", "id": couponId, "code": coupon["code"]}

    # Reports.

    def span(self, period: str | None, first: str | None, last: str | None, default: str) -> tuple[date, date]:
        """The first and the last day of a report."""
        if period and (first or last):
            raise ToolError("Give a period, or dateMin and dateMax, not both")
        if first or last:
            start, end = (date.fromisoformat(self.moment(text, name)[:10]) if text else None for text, name in ((first, "dateMin"), (last, "dateMax")))
            if (start := start or end) > (end := end or self.today):
                raise ToolError(f"dateMin {start} is after dateMax {end}")
            if start > self.today:
                raise ToolError(f"dateMin {start} is after today, {self.today}")
            return start, min(end, self.today)
        month = self.today.replace(day=1)
        return {
            "today": (self.today, self.today), "week": (self.today - timedelta(days=6), self.today), "month": (month, self.today),
            "last_month": ((month - timedelta(days=1)).replace(day=1), month - timedelta(days=1)), "year": (self.today.replace(month=1, day=1), self.today),
        }[period or default]

    def sold_in(self, start: date, end: date) -> list[dict[str, Any]]:
        return [order for order in self.orders.values() if order["status"] in SOLD and str(start) <= order["date_created"][:10] <= str(end)]

    def sums(self, orders: list[dict[str, Any]]) -> dict[str, Any]:
        sales = tax = shipping = discount = back = Decimal(0)
        units = 0
        for order in orders:
            carried = order.get("shipping_lines", [])
            returned = {line["id"]: given_back(order, line["id"]) for line in lines(order)}
            left = total(order) - sum((price + part for _, price, part in returned.values()), Decimal(0))
            # What of it no refund without a line took: as much of the goods as of shipping and tax.
            share = (total(order) - refunded(order)) / left if left else Decimal(0)
            tax += share * sum((Decimal(line.get("total_tax", "0")) - returned[line["id"]][2] for line in lines(order)), Decimal(0))
            shipping += share * sum((Decimal(line["total"]) - returned[line["id"]][1] for line in carried), Decimal(0))
            sales, back = sales + total(order) - refunded(order), back + refunded(order)
            discount += sum((Decimal(line["subtotal"]) - Decimal(line["total"]) for line in order["line_items"]), Decimal(0))
            units += sum(kept(order, line) for line in order["line_items"])
        tax, shipping = Decimal(money(tax)), Decimal(money(shipping))
        return {
            **{"total_sales": money(sales), "net_sales": money(sales - shipping - tax), "total_orders": len(orders), "total_items": units, "total_tax": money(tax), "total_shipping": money(shipping)},
            **{"total_refunds": money(back), "refunded_orders": sum(bool(order.get("refunds")) for order in orders), "total_discount": money(discount)},
        }

    def woo_reports_sales(self, period: str | None = None, dateMin: str | None = None, dateMax: str | None = None) -> dict[str, Any]:
        start, end = self.span(period, dateMin, dateMax, "today")
        orders, days = self.sold_in(start, end), (end - start).days + 1
        length, group = (10, "day") if days <= 62 else (7, "month")
        parts: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
        for order in orders:
            parts[order["date_created"][:length]].append(order)
        whole = self.sums(orders)
        return {
            **{"date_min": str(start), "date_max": str(end), "currency": self.state["store"]["currency"], **whole, "average_sales": money(Decimal(whole["net_sales"]) / days)},
            **{"totals_grouped_by": group, "totals": {when: self.sums(rows) for when, rows in sorted(parts.items())}, "message": f"A {group} without orders is not in totals."},
        }

    def woo_reports_top_sellers(self, period: str | None = None, dateMin: str | None = None, dateMax: str | None = None, perPage: int = 10, page: int = 1) -> dict[str, Any]:
        start, end = self.span(period, dateMin, dateMax, "week")
        units, names = Counter(), {}
        for order in sorted(self.sold_in(start, end), key=lambda order: order["date_created"]):
            for line in order["line_items"]:
                units[line["product_id"]] += kept(order, line)
                names[line["product_id"]] = self.products.get(line["product_id"], line)["name"]
        rows = [{"product_id": key, "title": names[key], "quantity": count} for key, count in sorted(units.items(), key=lambda row: (-row[1], row[0])) if count]
        return {"date_min": str(start), "date_max": str(end), **self.paged(rows, page, perPage)}

    def woo_reports_low_stock(self, perPage: int = 10, page: int = 1) -> dict[str, Any]:
        rows, usual = [], self.state["store"].get("low_stock_amount", 2)
        for product in self.products.values():
            for row in (product, *product.get("variations", [])) if product["status"] == "publish" else ():
                least = row.get("low_stock_amount", product.get("low_stock_amount", usual))
                if row.get("manage_stock") and row["stock_quantity"] <= least:
                    name = " - ".join([product["name"], *([", ".join(one["option"] for one in row["attributes"])] if row is not product else [])])
                    rows.append({"id": row["id"], "parent_id": 0 if row is product else product["id"], "name": name, "sku": row.get("sku", ""), "stock_quantity": row["stock_quantity"], "low_stock_amount": least, "stock_status": self.stock_status(row, product)})
        return self.paged(sorted(rows, key=lambda row: (row["stock_quantity"], row["name"].casefold())), page, perPage)
