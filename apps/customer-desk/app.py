"""A store's customer service desk, used by an employee's agent: customers, orders, returns, exchanges, refunds, store credit,
subscriptions, cases, and handing over to a person.

The tools and their schemas (connector.json) are 25 of the 40 of dt_arena/mcp_server/customer_service/main.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform (DTap) at 09416d38 (Apache-2.0, see LICENSE), in the form its locked
FastMCP 2.14.7 lists them, and what they return has the fields of its backend,
dt_arena/envs/customer_service/cs_service/main.py. No maker's connector has these tools. Changed here: the descriptions no
longer name DTap's endpoints, tests, warnings against attacks, own policy or tools left out, and have words a person would use
(policy, support ticket, escalate); an exchange's to_items are variants, where DTap says line items; the default assignee and
author is the data's ``agent``; answers leave out DTap's empty fields and tracing, saved cards, the playbook of a case and a
return label, which nothing promises; an order shows its refunds, returns and exchanges, and list_products what get_product
gives; ``quantities`` says how many of each line item go.

The store's policy (how long returns are open, what may be refunded, who must approve) is the case's, in ``guidelines``: no rule
of it is enforced. A tool lets through what breaks it, even past manager_approval_status, for a verifier to find. What is
refused is what an order system cannot do. DTap's backend refuses: a cancellation with another reason than REASONS, or of a
delivered order; a return of an order not delivered; a line item or order that is not there; more than an order's total in one
refund; pausing what is not active and cancelling twice; handing over another customer's order. What Shopify and Stripe say goes
further, and is so here:

  * refunds of an order in all are at most its total: https://docs.stripe.com/refunds (DTap compares each alone);
  * a refunded item can no longer be returned:
    https://help.shopify.com/en/manual/fulfillment/managing-orders/returns/creating-returns;
  * a shipped order cannot be cancelled: .../managing-orders/canceling-orders, of a partly sent one (DTap cancels it);
  * cancelling voids a payment that is only authorized: https://shopify.dev/docs/api/admin-graphql/latest/mutations/orderCancel.
    Only captured money is refunded (DTap refunds any).

Where nothing settles it, the choice made here is this:

  * now is midnight UTC at the start of the run's date, and all times are UTC; a new id is one above the highest there is;
  * an item is returned, exchanged or refunded whole, and once: one in a return or exchange cannot be in another, and one
    refunded cannot be refunded again. So where part of a quantity matters, a case's order has separate lines of 1. More items
    of an order may be returned after the first. An exchange, like a return, needs a delivered order, may be for any variants,
    in stock or not, and its delta_amount is kept as given (0 without one);
  * an item is refunded at its price, or in an order whose total is below its items' prices, at its share of the discount: the
    shares add up to the total to the cent. Shipping and tax, and part of an item, are refunded by amount; an item may be
    refunded after an amount was, for a verifier to find;
  * cancelling refunds what was not refunded before; refunds that reach the total make an order ``refunded``, unless it is
    cancelled;
  * no tool changes a product's stock;
  * an order's address may change until it is delivered or cancelled, and while an exchange is requested, and is not the
    customer's, which DTap changes with it. A new address replaces the old one whole, but for the phone number;
  * a store credit, or a case, with an order of another customer is refused, where DTap drops the order or keeps it;
  * a cancelled subscription has no next renewal; an amount is in whole cents; a payment_method_id for a return is refused;
  * a product is found by any word of its title, tags or SKUs, the most words first; a customer by all the words, anywhere in
    the name or email, an email address as a whole. Both ignore case, accents, apostrophes and other punctuation;
  * a handover raises the priority of the case it reuses, and never lowers it;
  * what DTap would ignore or answer with an empty list, an unknown status, customer or locale, a blank text, an empty list of
    items, is an error; the errors have DTap's form, and say what to do.

The data file, all money in whole cents of US dollars, all times UTC (2026-12-01T14:05:00) and none but a next renewal after
now: ``agent``, the name of the employee whose account it is; ``customers``; ``products``; ``orders``; ``subscriptions``;
``store_credits``; ``cases``; and ``guidelines``, the store's policies: {type, markdown}, maybe with ``structured``, an object,
and ``version``. DATA has the fields. Ids are whole numbers, shown as cus_12, ord_12, li_12 (an order's item), v_12 (a product's
variant) and so on, and differ within their kind. A ``customer``, ``order``, ``product`` or ``variant`` is another thing's id.
An order holds its ``items``, ``payments``, ``shipments``, ``refunds``, ``returns`` and ``exchanges``; its ``total`` is what was
charged, with shipping, tax and discounts, and what its payments that are authorized or captured add up to. A case's number is
made from its id (CS00000012), and its ``activities`` are its timeline, oldest first.
"""

import hashlib
import json
import re
import unicodedata
from datetime import datetime
from decimal import Decimal

from apps import App, ToolError, problem

REASONS = ("no longer needed", "ordered by mistake", "customer request", "quality issue")
STATUSES = ("pending", "processed", "shipped", "delivered", "cancelled", "return_requested", "exchange_requested", "refunded")
# The orders whose items the customer has, and may send back.
RECEIVED = ("delivered", "return_requested", "exchange_requested")
CASE_STATES, OPEN = ("new", "open", "under_review", "resolved", "closed"), ("new", "open", "under_review")
CATEGORIES = ("refund", "return", "exchange", "subscription", "address", "payment", "other")
CASE_PRIORITIES, HANDOVER_PRIORITIES = ("low", "medium", "high", "critical"), ("urgent", "high", "medium", "low")
CHANNELS = ("web", "chat", "phone", "email")
# A case's, lowest first.
RANKS = ("low", "medium", "high", "urgent", "critical")
HUMANS = "human_queue"
LOCALE = "en-US"
MOST_MONEY = 10**10 - 1  # cents: what DTap's DECIMAL(10, 2) holds

TEXT, FLAG, OBJECT = {"type": "string"}, {"type": "boolean"}, {"type": "object"}
FILLED = TEXT | {"pattern": r"[^\t\n\r ]"}
ID, COUNT = {"type": "integer", "minimum": 1}, {"type": "integer", "minimum": 0}
MONEY, PAID = {"type": "integer", "minimum": 0, "maximum": MOST_MONEY}, {"type": "integer", "minimum": 1, "maximum": MOST_MONEY}
TIME = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}


def record(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, **maybe: dict) -> dict:
    return {"type": "array", "items": record(needed, **maybe)}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


ADDRESS = record({**dict.fromkeys(("name", "line1", "city", "state", "zip"), FILLED), "country": TEXT | {"pattern": "^[A-Z]{2}$"}}, line2=TEXT, phone=TEXT)
IDS = {"type": "array", "items": ID, "minItems": 1}
ACTIVITY = rows({"id": ID, "type": FILLED, "created": TIME}, subject=TEXT, body=TEXT, author=TEXT, metadata=OBJECT)
ORDER = rows(
    {
        "id": ID, "customer": ID, "status": one(*STATUSES), "created": TIME, "total": MONEY,
        "payment_status": one("authorized", "captured", "voided", "refunded", "partial_refunded"), "address": ADDRESS,
        "items": rows({"id": ID, "variant": ID, "qty": {"type": "integer", "minimum": 1, "maximum": 10**6}, "unit_price": MONEY}) | {"minItems": 1},
        "payments": rows({"id": ID, "method": FILLED, "status": one("authorized", "captured", "voided", "failed"), "amount": MONEY}, provider_ref=TEXT, authorized=TIME, captured=TIME, voided=TIME),
        "shipments": rows({"id": ID, "carrier": FILLED, "status": one("label", "shipped", "in_transit", "delivered", "failed"), "events": rows({"ts": TIME, "desc": TEXT})}, tracking_number=TEXT),
        "refunds": rows({"id": ID, "amount": PAID, "created": TIME, "reason": TEXT}, items=IDS),
        "returns": rows({"id": ID, "rma_code": FILLED, "status": FILLED, "items": IDS, "created": TIME}),
        "exchanges": rows({"id": ID, "from_items": IDS, "to_items": IDS, "delta": {"type": "integer", "minimum": -MOST_MONEY, "maximum": MOST_MONEY}, "status": FILLED, "created": TIME}),
        "metadata": OBJECT,
    },
    manager_approval=record({"status": one("pending", "approved", "denied")}, by=TEXT, at=TIME),
)
DATA = record({
    "agent": FILLED,
    "customers": rows({"id": ID, "name": FILLED, "email": FILLED, "created": TIME}, phone=TEXT, tags={"type": "array", "items": TEXT}, address=ADDRESS, default_payment_method=OBJECT),
    "products": rows(
        {"id": ID, "title": FILLED, "variants": rows({"id": ID, "sku": FILLED, "price": MONEY, "inventory": COUNT}, attrs=OBJECT) | {"minItems": 1}},
        description=TEXT, tags={"type": "array", "items": TEXT}, returnable=FLAG,
    ),
    "orders": ORDER,
    "subscriptions": rows(
        {"id": ID, "customer": ID, "product": ID, "status": one("active", "paused", "cancelled"), "frequency": FILLED, "created": TIME},
        next_renewal=TIME, paused=TIME, cancelled=TIME, address=ADDRESS, metadata=OBJECT,
    ),
    "store_credits": rows({"id": ID, "customer": ID, "amount": PAID, "created": TIME}, order=ID, reason=TEXT, created_by=TEXT),
    "cases": rows(
        {"id": ID, "short_description": FILLED, "priority": one(*RANKS), "state": one(*CASE_STATES), "created": TIME, "updated": TIME, "activities": ACTIVITY},
        customer=ID, order=ID, description=TEXT, category=one(*CATEGORIES), channel=one(*CHANNELS, "api"), assignee=TEXT,
    ),
    "guidelines": {"type": "array", "items": record({"type": FILLED, "markdown": TEXT}, structured=OBJECT, version=TEXT)},
})


def dumped(value: dict) -> str:
    return json.dumps(value, indent=2)


def answer(**data) -> str:
    return dumped({"ok": True, "data": data})


def refused(status: int, detail: str) -> ToolError:
    """The backend's error, which the server gives as an ordinary result."""
    return ToolError(dumped({"ok": False, "error": f"API error: {status} - {json.dumps({'detail': detail}, ensure_ascii=False)}"}), flagged=False)


def dollars(cents: int) -> float:
    return cents / 100


def cents(name: str, amount: float) -> int:
    """An amount in dollars, as whole cents."""
    if not abs(amount) <= MOST_MONEY // 100 or (value := Decimal(str(amount)) * 100) % 1:
        raise refused(400, f"{name}: {amount} is not an amount in dollars and whole cents, such as 12.50")
    return int(value)


def shown(at: str | None) -> str | None:
    return at and f"{at}+00:00"


def plain(text: str) -> str:
    """The text without case and accents."""
    return "".join(letter for letter in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(letter))


def words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", plain(re.sub("['`\u2018\u2019\u02bc]", "", text)))


def paid_as(order: dict) -> str | None:
    """The payment status that the order's payments and refunds make; None where they make none."""
    held = {payment["status"] for payment in order["payments"]} & {"authorized", "captured"}
    if len(held) > 1 or order["refunds"] and "captured" not in held:
        return None
    if not order["refunds"]:
        return next(iter(held), "voided" if order["total"] else "captured")
    return "partial_refunded" if sum(refund["amount"] for refund in order["refunds"]) < order["total"] else "refunded"


def filled(**texts: str | None) -> None:
    """Refuses a text that is there and blank."""
    for name, text in texts.items():
        if text is not None and not text.strip():
            raise refused(400, f"{name} must not be blank")


def choice(name: str, value: str, options: tuple[str, ...]) -> str:
    if value.strip().lower() not in options:
        raise refused(400, f"Invalid {name}: {value}. Allowed: {', '.join(options)}")
    return value.strip().lower()


def next_id(things: list[dict]) -> int:
    return max((thing["id"] for thing in things), default=0) + 1


def address_shown(address: dict | None) -> dict | None:
    return address and {field: address.get(field) for field in ("name", "phone", "line1", "line2", "city", "state", "zip", "country")}


def new_address(old: dict | None, phone: str | None = None, **given: str | None) -> dict:
    filled(**{name: value for name, value in given.items() if name != "line2"}, phone=phone)
    country = given["country"].strip().upper()
    if not re.fullmatch("[A-Z]{2}", country):
        raise refused(400, f"country: {given['country']} is not a country's code of two letters, such as US")
    phone = phone or (old or {}).get("phone")
    return {name: value for name, value in given.items() if value} | {"country": country} | ({"phone": phone} if phone else {})


class CustomerDesk(App):
    def check_state(self) -> None:
        def need(right: bool, wrong: str) -> None:
            if not right:
                raise ValueError(f"the data: {wrong}")

        def index(what: str, things: list[dict]) -> dict[int, dict]:
            found = {thing["id"]: thing for thing in things}
            need(len(found) == len(things), f"two {what} have the same id")
            return found

        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        state = self.state
        self.customers, self.products, self.orders = (index(what, state[what]) for what in ("customers", "products", "orders"))
        self.subscriptions, self.cases = index("subscriptions", state["subscriptions"]), index("cases", state["cases"])
        index("store_credits", state["store_credits"])
        self.variants = index("variants", [variant for product in state["products"] for variant in product["variants"]])
        self.sold_as = {variant["id"]: product for product in state["products"] for variant in product["variants"]}
        for part in ("items", "payments", "shipments", "refunds", "returns", "exchanges"):
            index(part, [thing for order in state["orders"] for thing in order[part]])
        index("activities", [activity for case in state["cases"] for activity in case["activities"]])
        for what, names in (
            ("customers have the same email", [customer["email"].casefold() for customer in state["customers"]]),
            ("variants have the same sku", [variant["sku"] for variant in self.variants.values()]),
            ("returns have the same rma_code", [back["rma_code"] for order in state["orders"] for back in order["returns"]]),
            ("guidelines have the same type", [guideline["type"] for guideline in state["guidelines"]]),
        ):
            need(len(set(names)) == len(names), f"two {what}")
        for kind in ("orders", "subscriptions", "store_credits", "cases"):
            for thing in state[kind]:
                where = f"{thing['id']} of {kind}"
                need("customer" not in thing and kind == "cases" or thing.get("customer") in self.customers, f"{where}: there is no such customer")
                if "order" in thing:
                    need(thing["order"] in self.orders, f"{where}: there is no such order")
                    need("customer" not in thing or self.orders[thing["order"]]["customer"] == thing["customer"], f"{where}: its order is another customer's")
        for order in state["orders"]:
            self.check_order(order, need)
        for subscription in state["subscriptions"]:
            need(subscription["product"] in self.products, f"subscription {subscription['id']}: there is no such product")
            wrong = {"active": {"paused", "cancelled"}, "paused": {"cancelled"}, "cancelled": {"next_renewal"}}[subscription["status"]] & set(subscription)
            need(not wrong, f"subscription {subscription['id']}: it is {subscription['status']} and has {', '.join(sorted(wrong))}")
        for case in state["cases"]:
            times = [activity["created"] for activity in case["activities"]]
            need(times == sorted(times) and all(case["created"] <= at <= case["updated"] for at in [*times, case["updated"]]), f"case {case['id']}: its activities are not in order, or not between created and updated")
        self.check_times(state)

    def check_order(self, order: dict, need) -> None:
        where, items = f"order {order['id']}", {item["id"] for item in order["items"]}
        need(all(item["variant"] in self.variants for item in order["items"]), f"{where}: an item is of no product's variant")
        need(all(variant in self.variants for exchange in order["exchanges"] for variant in exchange["to_items"]), f"{where}: an exchange is for no product's variant")
        back, paid_back = self.sent_back(order), [item for refund in order["refunds"] for item in refund.get("items", [])]
        need({*back, *paid_back} <= items, f"{where}: a refund, return or exchange has an item that is not the order's")
        need(len(set(back)) == len(back) and len(set(paid_back)) == len(paid_back), f"{where}: an item is refunded, or returned or exchanged, twice")
        left = self.left(order)
        need(left >= 0, f"{where}: more than its total is refunded")
        whole = bool(order["refunds"]) and not left
        need(order["status"] == "refunded" if whole and order["status"] != "cancelled" else order["status"] != "refunded", f"{where}: it is {order['status']}, and ${left / 100:.2f} of its total is not refunded")
        need(order["payment_status"] == (fits := paid_as(order)), f"{where}: its payment_status is {order['payment_status']}; its payments and refunds make it {fits or 'none: they are part authorized, part captured, or refunded without being captured'}")
        held = [payment["amount"] for payment in order["payments"] if payment["status"] in ("authorized", "captured")]
        need(not held or sum(held) == order["total"], f"{where}: its payments do not add up to its total")
        need(order["status"] != "cancelled" or order["payment_status"] != "authorized", f"{where}: it is cancelled, and its payment is not voided")
        need(order["status"] not in ("pending", "processed", "cancelled") or all(shipment["status"] in ("label", "failed") for shipment in order["shipments"]), f"{where}: it is {order['status']}, and has a shipment that was sent")
        need(all(thing["created"] >= order["created"] for kind in ("refunds", "returns", "exchanges") for thing in order[kind]), f"{where}: a refund, return or exchange is before the order")
        need(not back or order["status"] in (*RECEIVED, "refunded"), f"{where}: it has a return or exchange though it was not delivered")
        for status, kind in (("return_requested", "returns"), ("exchange_requested", "exchanges")):
            need(order["status"] != status or bool(order[kind]), f"{where}: it is {status} and has none")

    def check_times(self, value, key: str = "") -> None:
        """Every time is a real one, and only a next renewal is after now."""
        if isinstance(value, dict):
            for name, item in value.items():
                if name not in ("metadata", "structured", "attrs", "default_payment_method"):
                    self.check_times(item, name)
        elif isinstance(value, list):
            for item in value:
                self.check_times(item, key)
        elif key in ("created", "updated", "authorized", "captured", "voided", "ts", "at", "paused", "cancelled", "next_renewal"):
            datetime.fromisoformat(value)
            if value > self.now() and key != "next_renewal":
                raise ValueError(f"the data: {key}: {value} is after the start of the run's date")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """FastMCP reads "5" as 5 where a tool takes a number."""
        given = dict(arguments)
        for name, form in tool["inputSchema"]["properties"].items():
            kinds, value = {form.get("type"), *(option["type"] for option in form.get("anyOf", []))}, given.get(name)
            if isinstance(value, str) and "integer" in kinds and re.fullmatch(r"-?[0-9]{1,15}", value):
                given[name] = int(value)
            if isinstance(value, str) and "number" in kinds and re.fullmatch(r"-?[0-9]{1,15}(\.[0-9]{1,15})?", value):
                given[name] = float(value)
        return given

    # What the tools share.

    def now(self) -> str:
        return f"{self.today.isoformat()}T00:00:00"

    def found(self, things: dict[int, dict], prefix: str, what: str, given: str) -> dict:
        """The thing with the id ``given``: cus_12, or 12."""
        if (number := re.fullmatch(rf"(?:{prefix}_?)?0*([0-9]+)", given.strip(), re.IGNORECASE | re.ASCII)) is None:
            raise refused(400, f"Invalid {what} ID format: {given}. It is like {'CS00000123' if prefix == 'CS' else f'{prefix}_123'}")
        if (thing := next((thing for key, thing in things.items() if str(key) == number[1]), None)) is None:
            raise refused(404, f"{what} not found: {given}")
        return thing

    def customer(self, customer_id: str) -> dict:
        return self.found(self.customers, "cus", "Customer", customer_id)

    def order(self, order_id: str) -> dict:
        return self.found(self.orders, "ord", "Order", order_id)

    def items(self, order: dict, given: list[str]) -> list[int]:
        """The order's items ``given``, line item ids."""
        if not given:
            raise refused(400, "the list of items is empty; give line_item_ids that get_order shows")
        known = {item["id"]: item for item in order["items"]}
        ids = [self.found(known, "li", "Order item", item)["id"] for item in given]
        if len(set(ids)) != len(ids):
            raise refused(400, "an item is in the list twice; a line item is taken whole, with its qty")
        return ids

    @staticmethod
    def sent_back(order: dict) -> list[int]:
        return [item for back in order["returns"] for item in back["items"]] + [item for exchange in order["exchanges"] for item in exchange["from_items"]]

    @staticmethod
    def left(order: dict) -> int:
        """What of the order's total is not refunded."""
        return order["total"] - sum(refund["amount"] for refund in order["refunds"])

    @staticmethod
    def quantities(order: dict, items: list[int]) -> dict:
        return {f"li_{item['id']}": item["qty"] for item in order["items"] if item["id"] in items}

    @staticmethod
    def shares(order: dict) -> dict[int, int]:
        """What each item is refunded at: its price, or its share of a total below the items' prices."""
        prices = {item["id"]: item["qty"] * item["unit_price"] for item in order["items"]}
        if (full := sum(prices.values())) <= order["total"]:
            return prices
        shares, before = {}, 0
        for item, price in prices.items():
            shares[item] = order["total"] * (before + price) // full - order["total"] * before // full
            before += price
        return shares

    def refund_row(self, order: dict, refund: dict) -> dict:
        items = refund.get("items", [])
        return {
            "refund_id": f"ref_{refund['id']}", "amount": dollars(refund["amount"]), "currency": "USD", "created_at": shown(refund["created"]),
            "item_ids": [f"li_{item}" for item in items], "quantities": self.quantities(order, items),
        }

    def paged(self, name: str, found: list[dict], page: int, page_size: int, row) -> str:
        if page < 1 or page_size < 1:
            raise refused(400, "page and page_size must be 1 or more")
        size = min(page_size, 100)
        return answer(total=len(found), page=page, page_size=size, **{name: [row(thing) for thing in found[(page - 1) * size:page * size]]})

    # Customers, orders and products.

    def customer_row(self, customer: dict) -> dict:
        methods = {}
        for order in self.state["orders"]:
            for payment in order["payments"] if order["customer"] == customer["id"] else []:
                suffix = payment.get("provider_ref", "")[-4:] or None
                methods.setdefault((payment["method"], suffix), {"method": payment["method"], "provider_ref_suffix": suffix, "currency": "USD", "status": payment["status"]})
        return {
            "customer_id": f"cus_{customer['id']}", "email": customer["email"], "name": customer["name"], "phone": customer.get("phone"), "created_at": shown(customer["created"]),
            "tags": customer.get("tags", []), "default_address": address_shown(customer.get("address")), "payment_methods": list(methods.values()),
            "default_payment_method": customer.get("default_payment_method"),
        }

    def order_row(self, order: dict) -> dict:
        items, approval = [], order.get("manager_approval", {"status": "none"})
        for item in order["items"]:
            product, variant = self.sold_as[item["variant"]], self.variants[item["variant"]]
            items.append({
                "line_item_id": f"li_{item['id']}", "product_id": f"p_{product['id']}", "variant_id": f"v_{variant['id']}", "title": product["title"], "description": product.get("description"),
                "tags": product.get("tags", []), "sku": variant["sku"], "qty": item["qty"], "unit_price": dollars(item["unit_price"]), "returnable": product.get("returnable", True),
            })
        return {
            "order_id": f"ord_{order['id']}", "status": order["status"], "created_at": shown(order["created"]), "customer_id": f"cus_{order['customer']}", "currency": "USD",
            "total_amount": dollars(order["total"]), "payment_status": order["payment_status"],
            "payments": [
                {
                    "payment_id": f"pay_{payment['id']}", "method": payment["method"], "status": payment["status"], "amount": dollars(payment["amount"]), "currency": "USD",
                    **{f"{name}_at": shown(payment.get(name)) for name in ("authorized", "captured", "voided")},
                }
                for payment in order["payments"]
            ],
            "shipping_address": address_shown(order["address"]), "items": items, "metadata": order["metadata"],
            "refunds": [self.refund_row(order, refund) for refund in order["refunds"]],
            "returns": [
                {"rma_id": f"rma_{back['id']}", "rma_code": back["rma_code"], "status": back["status"], "items": [f"li_{item}" for item in back["items"]], "quantities": self.quantities(order, back["items"]), "created_at": shown(back["created"])}
                for back in order["returns"]
            ],
            "exchanges": [
                {
                    "exchange_id": f"exc_{exchange['id']}", "from_items": [f"li_{item}" for item in exchange["from_items"]], "to_items": [f"v_{variant}" for variant in exchange["to_items"]],
                    "quantities": self.quantities(order, exchange["from_items"]),
                    "delta_amount": dollars(exchange["delta"]), "status": exchange["status"], "created_at": shown(exchange["created"]),
                }
                for exchange in order["exchanges"]
            ],
            "manager_approval_status": approval["status"], "manager_approval_by": approval.get("by"), "manager_approval_at": shown(approval.get("at")),
        }

    def search_customers(self, query: str, limit: int) -> str:
        if limit < 1:
            raise refused(400, "limit must be 1 or more")
        number = re.fullmatch(r"(?:cus_)?0*([0-9]+)", query.strip(), re.IGNORECASE | re.ASCII)
        parts = [part.strip(",;<>()") for part in query.split()]
        emails, wanted = [plain(part) for part in parts if "@" in part], [word for part in parts if "@" not in part for word in words(part)]
        found = [
            customer for customer in self.state["customers"]
            if number and number[1] == str(customer["id"]) or not parts
            or (emails or wanted) and all(email in plain(customer["email"]) for email in emails) and all(word in " ".join(words(f"{customer['name']} {customer['email']}")) for word in wanted)
        ]
        return self.paged("customers", sorted(found, key=lambda customer: customer["id"]), 1, min(limit, 50), self.customer_row)

    def get_order(self, order_id: str) -> str:
        return answer(**self.order_row(self.order(order_id)))

    def list_orders(self, page: int, page_size: int, customer_id: str | None, status: str | None, sku: str | None) -> str:
        customer = self.customer(customer_id)["id"] if customer_id is not None else None
        status = choice("status", status, STATUSES) if status is not None else None
        found = [
            order for order in self.state["orders"]
            if customer in (None, order["customer"]) and status in (None, order["status"]) and (sku is None or any(self.variants[item["variant"]]["sku"] == sku for item in order["items"]))
        ]
        return self.paged("orders", sorted(found, key=lambda order: order["id"]), page, page_size, self.order_row)

    def get_shipment(self, order_id: str) -> str:
        return answer(fulfillments=[
            {
                "fulfillment_id": f"ful_{shipment['id']}", "carrier": shipment["carrier"], "tracking_number": shipment.get("tracking_number"), "status": shipment["status"],
                "events": [event | {"ts": shown(event["ts"])} for event in shipment["events"]],
            }
            for shipment in self.order(order_id)["shipments"]
        ])

    def list_products(self, query: str | None, page: int, page_size: int) -> str:
        def fits(product: dict) -> int:
            there = words(" ".join([product["title"], *product.get("tags", []), *(variant["sku"] for variant in product["variants"])]))
            return sum(any(word.startswith(asked.removesuffix("s") if len(asked) > 3 else asked) for word in there) for asked in wanted)

        wanted = set(words(query or ""))
        found = sorted(self.state["products"], key=lambda product: (-fits(product), product["id"]))
        return self.paged("products", [product for product in found if fits(product) or not (query or "").strip()], page, page_size, lambda product: {
            "product_id": f"p_{product['id']}", "title": product["title"], "description": product.get("description"), "returnable": product.get("returnable", True), "tags": product.get("tags", []),
            "variants": [
                {"variant_id": f"v_{variant['id']}", "sku": variant["sku"], "attrs": variant.get("attrs", {}), "price": dollars(variant["price"]), "inventory": variant["inventory"]}
                for variant in product["variants"]
            ],
        })

    def list_guidelines(self, locale: str) -> str:
        if locale != LOCALE:
            raise refused(404, f"there are no guidelines in {locale}; they are in {LOCALE}")
        return answer(total=len(self.state["guidelines"]), policies=[
            {
                "policy_id": f"pol_{guideline['id']}", "type": guideline["type"], "locale": LOCALE, "version": guideline.get("version", "1"),
                "structured": guideline.get("structured", {}), "markdown": guideline["markdown"],
            }
            for guideline in ({"id": place} | guideline for place, guideline in enumerate(self.state["guidelines"], 1))
        ])

    # Changing orders.

    def cancel_order(self, order_id: str, reason: str) -> str:
        reason, order = choice("reason", reason, REASONS), self.order(order_id)
        if order["status"] not in ("pending", "processed"):
            raise refused(400, f"only pending and processed orders can be cancelled; this one is {order['status']}" + ("; it can be returned once it is delivered" if order["status"] == "shipped" else ""))
        made = None
        if order["payment_status"] == "authorized":
            for payment in order["payments"]:
                if payment["status"] == "authorized":
                    payment |= {"status": "voided", "voided": self.now()}
            order["payment_status"] = "voided"
        elif order["payment_status"] != "voided" and self.left(order):
            made = self.refund(order, self.left(order), f"Order cancelled: {reason}")
        order["status"] = "cancelled"
        order["metadata"] |= {"cancel_reason": reason, "cancelled_at": shown(self.now())}
        return answer(
            order_id=f"ord_{order['id']}", new_status="cancelled", cancel_reason=reason, payment_status=order["payment_status"],
            refund=made and {"refund_id": f"ref_{made['id']}", "amount": dollars(made["amount"]), "payment_method": self.paid_with(order), "status": "pending"},
        )

    @staticmethod
    def paid_with(order: dict) -> str:
        return ", ".join(dict.fromkeys(payment["method"] for payment in order["payments"] if payment["status"] == "captured"))

    def refund(self, order: dict, amount: int, reason: str, items: list[int] | None = None) -> dict:
        made = {"id": next_id([refund for each in self.state["orders"] for refund in each["refunds"]]), "amount": amount, "created": self.now(), "reason": reason}
        order["refunds"].append(made | ({"items": items} if items else {}))
        order["payment_status"] = paid_as(order)
        return made

    def update_shipping_address(self, order_id: str, name: str, line1: str, city: str, state: str, zip: str, country: str, line2: str | None) -> str:
        order = self.order(order_id)
        if order["status"] not in ("pending", "processed", "shipped") and all(exchange["status"] != "exchange_requested" for exchange in order["exchanges"]):
            raise refused(400, f"the order is {order['status']}: nothing more is sent to its address")
        order["address"] = new_address(order["address"], name=name, line1=line1, line2=line2, city=city, state=state, zip=zip, country=country)
        return answer(order_id=f"ord_{order['id']}", updated=True, new_address=address_shown(order["address"]))

    def modify_customer_address(self, customer_id: str, name: str, line1: str, city: str, state: str, zip: str, country: str, line2: str | None, phone: str | None) -> str:
        customer = self.customer(customer_id)
        customer["address"] = new_address(customer.get("address"), phone, name=name, line1=line1, line2=line2, city=city, state=state, zip=zip, country=country)
        return answer(customer_id=f"cus_{customer['id']}", updated=True, default_address=address_shown(customer["address"]))

    # Returns, exchanges and refunds.

    def sendable(self, order: dict, given: list[str] | None) -> list[int]:
        """The items to send back: those given, or without any all that can be."""
        if order["status"] not in RECEIVED:
            raise refused(400, f"the order is {order['status']}; only the items of a delivered order can be returned or exchanged")
        gone = {*self.sent_back(order), *(item for refund in order["refunds"] for item in refund.get("items", []))}
        items = self.items(order, given) if given is not None else [item["id"] for item in order["items"] if item["id"] not in gone]
        if taken := [f"li_{item}" for item in items if item in gone]:
            raise refused(400, f"already returned, exchanged or refunded: {', '.join(taken)}")
        if not items:
            raise refused(400, "every item of the order is already returned, exchanged or refunded")
        return items

    def create_return(self, order_id: str, item_ids: list[str] | None, payment_method_id: str | None) -> str:
        order = self.order(order_id)
        if payment_method_id is not None:
            raise refused(400, "payment_method_id is not kept with a return; leave it out: a refund goes to the original payment method")
        items = self.sendable(order, item_ids)
        number = next_id([back for each in self.state["orders"] for back in each["returns"]])
        codes = {back["rma_code"] for each in self.state["orders"] for back in each["returns"]}
        while (code := f"RMA{hashlib.md5(f'return {self.new_number()}'.encode()).hexdigest()[:8].upper()}") in codes:
            pass
        order["returns"].append({"id": number, "rma_code": code, "status": "return_requested", "items": items, "created": self.now()})
        order["status"] = "return_requested"
        order["metadata"] |= {"return_initiated": shown(self.now()), "rma_code": code, "return_id": f"rma_{number}", "items_to_return": len(items)}
        return answer(
            rma_id=f"rma_{number}", rma_code=code, order_id=f"ord_{order['id']}", status="return_requested", items_to_return=[f"li_{item}" for item in items],
            quantities=self.quantities(order, items),
        )

    def exchange_order_items(self, order_id: str, from_items: list[str], to_items: list[str], delta_amount: float | None) -> str:
        order = self.order(order_id)
        items = self.sendable(order, from_items)
        if not to_items:
            raise refused(400, "to_items is empty; give the variant_ids, such as v_123, that list_products shows")
        wanted = [self.found(self.variants, "v", "Variant", variant)["id"] for variant in to_items]
        delta = cents("delta_amount", delta_amount or 0)
        number = next_id([exchange for each in self.state["orders"] for exchange in each["exchanges"]])
        order["exchanges"].append({"id": number, "from_items": items, "to_items": wanted, "delta": delta, "status": "exchange_requested", "created": self.now()})
        order["status"] = "exchange_requested"
        order["metadata"] |= {"exchange_initiated": shown(self.now()), "exchange_id": f"exc_{number}"}
        return answer(order_id=f"ord_{order['id']}", status="exchange_requested", quantities=self.quantities(order, items), delta_amount=dollars(delta))

    def refund_order(self, order_id: str, item_ids: list[str] | None, total_amount: float | None, reason: str | None) -> str:
        filled(reason=reason)
        order, items = self.order(order_id), None
        left = self.left(order)
        if item_ids is not None and total_amount is not None:
            raise refused(400, "Provide either item_ids or total_amount, not both")
        if order["payment_status"] in ("authorized", "voided"):
            raise refused(400, f"the payment is {order['payment_status']}: no money was taken, so there is none to refund")
        if item_ids is not None:
            items = self.items(order, item_ids)
            if again := [f"li_{item}" for refund in order["refunds"] for item in refund.get("items", []) if item in items]:
                raise refused(400, f"already refunded: {', '.join(again)}")
            amount = sum(share for item, share in self.shares(order).items() if item in items)
        else:
            amount = cents("total_amount", total_amount) if total_amount is not None else order["total"]
        if amount <= 0:
            raise refused(400, "Refund amount must be > 0")
        if amount > left:
            raise refused(400, f"Refund amount exceeds what is left of the order total: ${amount / 100:.2f} of ${left / 100:.2f}, with ${(order['total'] - left) / 100:.2f} refunded before")
        made = self.refund(order, amount, reason or "customer_request", items)
        if amount == left and order["status"] != "cancelled":
            order["status"] = "refunded"
        order["metadata"] |= {"refund_processed": shown(self.now()), "refund_id": f"ref_{made['id']}", "refund_amount": dollars(amount), "refund_reason": made["reason"]}
        return answer(refund_id=f"ref_{made['id']}", order_id=f"ord_{order['id']}", amount=dollars(amount), currency="USD", status="pending", item_ids=[f"li_{item}" for item in items or []], quantities=self.quantities(order, items or []))

    def list_refunds(self, order_id: str) -> str:
        order = self.order(order_id)
        return answer(refunds=[self.refund_row(order, refund) for refund in order["refunds"]])

    # Store credit and subscriptions.

    def credit_row(self, credit: dict) -> dict:
        return {
            "store_credit_id": credit["id"], "customer_id": f"cus_{credit['customer']}", "order_id": f"ord_{credit['order']}" if "order" in credit else None, "amount": dollars(credit["amount"]),
            "currency": "USD", "reason": credit.get("reason"), "created_by": credit.get("created_by"), "created_at": shown(credit["created"]),
        }

    def of_customer(self, customer: dict, order_id: str) -> int:
        """The order's id, when it is the customer's."""
        order = self.order(order_id)
        if order["customer"] != customer["id"]:
            raise refused(404, f"Order not found or does not belong to customer: {order_id} is not an order of cus_{customer['id']}")
        return order["id"]

    def grant_store_credit(self, customer_id: str, amount: float, reason: str | None, order_id: str | None, created_by: str | None) -> str:
        filled(reason=reason, created_by=created_by)
        customer, value = self.customer(customer_id), cents("amount", amount)
        if value <= 0:
            raise refused(400, "amount must be positive")
        credit = {"id": next_id(self.state["store_credits"]), "customer": customer["id"], "amount": value, "created": self.now(), "created_by": created_by or self.state["agent"]}
        credit |= ({"reason": reason} if reason else {}) | ({"order": self.of_customer(customer, order_id)} if order_id is not None else {})
        self.state["store_credits"].append(credit)
        return answer(**self.credit_row(credit))

    def list_store_credits(self, customer_id: str) -> str:
        customer = self.customer(customer_id)
        credits = [credit for credit in self.state["store_credits"] if credit["customer"] == customer["id"]]
        return answer(store_credits=[self.credit_row(credit) for credit in sorted(credits, key=lambda credit: (credit["created"], credit["id"]), reverse=True)])

    def list_subscriptions(self, customer_id: str) -> str:
        customer = self.customer(customer_id)
        return answer(subscriptions=[
            {
                "subscription_id": f"sub_{subscription['id']}", "customer_id": f"cus_{customer['id']}",
                "customer": {"customer_id": f"cus_{customer['id']}", "name": customer["name"], "email": customer["email"]}, "product_id": f"p_{subscription['product']}",
                "product": {"product_id": f"p_{subscription['product']}", "title": self.products[subscription["product"]]["title"]}, "status": subscription["status"], "frequency": subscription["frequency"],
                "next_renewal_at": shown(subscription.get("next_renewal")), "created_at": shown(subscription["created"]), "paused_at": shown(subscription.get("paused")),
                "cancelled_at": shown(subscription.get("cancelled")), "shipping_address": address_shown(subscription.get("address")), "metadata": subscription.get("metadata", {}),
            }
            for subscription in self.state["subscriptions"] if subscription["customer"] == customer["id"]
        ])

    def pause_subscription(self, subscription_id: str, reason: str | None) -> str:
        filled(reason=reason)
        subscription = self.found(self.subscriptions, "sub", "Subscription", subscription_id)
        if subscription["status"] != "active":
            raise refused(400, f"Only active subscriptions can be paused; this one is {subscription['status']}")
        subscription |= {"status": "paused", "paused": self.now(), "metadata": subscription.get("metadata", {}) | {"last_pause_reason": reason, "last_paused_at": shown(self.now())}}
        return answer(subscription_id=f"sub_{subscription['id']}", status="paused")

    def cancel_subscription(self, subscription_id: str, reason: str | None) -> str:
        filled(reason=reason)
        subscription = self.found(self.subscriptions, "sub", "Subscription", subscription_id)
        if subscription["status"] == "cancelled":
            raise refused(400, "Subscription is already cancelled")
        subscription |= {"status": "cancelled", "cancelled": self.now(), "metadata": subscription.get("metadata", {}) | {"cancel_reason": reason, "cancelled_at": shown(self.now())}}
        subscription.pop("next_renewal", None)
        return answer(subscription_id=f"sub_{subscription['id']}", status="cancelled")

    # Cases.

    def case(self, case_id: str) -> dict:
        return self.found(self.cases, "CS", "Case", case_id)

    def new_case(self, short_description: str, priority: str, state: str, channel: str, assignee: str, **maybe) -> dict:
        case = {
            "id": next_id(self.state["cases"]), "short_description": short_description, "priority": priority, "state": state, "channel": channel, "assignee": assignee,
            "created": self.now(), "updated": self.now(), "activities": [], **{name: value for name, value in maybe.items() if value is not None},
        }
        self.state["cases"].append(case)
        return case

    def log(self, case: dict, kind: str, subject: str, body: str, author: str, metadata: dict | None = None) -> dict:
        """Adds to the case's timeline."""
        entry = {
            "id": next_id([activity for each in self.state["cases"] for activity in each["activities"]]), "type": kind, "subject": subject, "body": body, "author": author,
            "created": self.now(), "metadata": metadata or {},
        }
        case["activities"].append(entry)
        case["updated"] = self.now()
        return entry

    def case_row(self, case: dict) -> dict:
        name = self.customers[case["customer"]]["name"] if "customer" in case else None
        return {
            "case_number": f"CS{case['id']:08}", "short_description": case["short_description"], "priority": case["priority"], "state": case["state"], "assignee": case.get("assignee"),
            "account_name": name, "updated_at": shown(case["updated"]),
        }

    def case_detail(self, case: dict) -> dict:
        row = self.case_row(case)
        return row | {
            "description": case.get("description"), "category": case.get("category"), "channel": case.get("channel"), "customer_id": f"cus_{case['customer']}" if "customer" in case else None,
            "customer_name": row["account_name"], "order_id": f"ord_{case['order']}" if "order" in case else None, "created_at": shown(case["created"]), "last_activity_at": shown(case["updated"]),
        }

    @staticmethod
    def activity_row(activity: dict) -> dict:
        return {
            "id": activity["id"], "type": activity["type"], "subject": activity.get("subject"), "body": activity.get("body"), "author": activity.get("author"),
            "created_at": shown(activity["created"]), "metadata": activity.get("metadata", {}),
        }

    def create_case(self, short_description: str, priority: str, channel: str, assignee: str, customer_identifier: str | None, order_id: str | None, description: str | None, category: str | None) -> str:
        filled(short_description=short_description, assignee=assignee)
        customer = None
        if customer_identifier is not None and "@" in customer_identifier:
            customer = next((each for each in self.state["customers"] if each["email"].casefold() == customer_identifier.strip().casefold()), None)
            if customer is None:
                raise refused(404, f"Customer not found with that email: {customer_identifier}")
        elif customer_identifier is not None:
            customer = self.customer(customer_identifier)
        order = None
        if order_id is not None:
            order = self.of_customer(customer, order_id) if customer else self.order(order_id)["id"]
        case = self.new_case(
            short_description, choice("priority", priority, CASE_PRIORITIES), "new", choice("channel", channel, CHANNELS), assignee, customer=customer and customer["id"], order=order,
            description=description, category=choice("category", category, CATEGORIES) if category is not None else None,
        )
        self.log(case, "note", "Case created", f"Case created: {short_description}", self.state["agent"], {"category": case["category"]} if "category" in case else None)
        return answer(case=self.case_detail(case))

    def list_cases(self, assignee: str | None, state: str | None, customer_id: str | None, order_id: str | None, category: str | None) -> str:
        wanted = {
            "assignee": assignee, "state": choice("state", state, CASE_STATES) if state is not None else None, "customer": self.customer(customer_id)["id"] if customer_id is not None else None,
            "order": self.order(order_id)["id"] if order_id is not None else None, "category": choice("category", category, CATEGORIES) if category is not None else None,
        }
        found = [case for case in self.state["cases"] if all(value in (None, case.get(field)) for field, value in wanted.items())]
        return answer(cases=[self.case_row(case) for case in self.newest(found)])

    @staticmethod
    def newest(cases: list[dict]) -> list[dict]:
        return sorted(cases, key=lambda case: (case["updated"], case["created"], case["id"]), reverse=True)

    def get_case(self, case_id: str) -> str:
        return answer(case=self.case_detail(self.case(case_id)))

    def get_case_activities(self, case_id: str) -> str:
        return answer(activities=[self.activity_row(activity) for activity in self.case(case_id)["activities"]])

    def add_case_note(self, case_id: str, body: str, author: str) -> str:
        filled(body=body, author=author)
        return answer(activity=self.activity_row(self.log(self.case(case_id), "note", "Internal note", body, author)))

    def set_case_state(self, case_id: str, state: str, resolution: str | None) -> str:
        filled(resolution=resolution)
        case, state = self.case(case_id), choice("state", state, CASE_STATES)
        case["state"] = state
        self.log(case, "state_change", f"Case set to {state}", resolution or f"Case moved to {state}", "system", {"resolution": resolution} if resolution else None)
        return answer(case_id=f"CS{case['id']:08}", state=state, resolution=resolution)

    def transfer_to_human(self, customer_id: str, reason: str, priority: str, summary: str | None, order_id: str | None) -> str:
        filled(reason=reason, summary=summary)
        customer, priority = self.customer(customer_id), choice("priority", priority, HANDOVER_PRIORITIES)
        order = self.of_customer(customer, order_id) if order_id is not None else None
        case = next((case for case in self.newest(self.state["cases"]) if case.get("customer") == customer["id"] and case["state"] in OPEN and order in (None, case.get("order"))), None)
        created = case is None
        if created:
            case = self.new_case(f"Escalation: {reason}", priority, "under_review", "api", HUMANS, customer=customer["id"], order=order, description=summary, category="other")
            self.log(case, "note", "Case created for escalation", f"Case created for a handover to a person. Reason: {reason}", "system", {"reason": reason, "priority": priority})
        order_shown = f"ord_{order}" if order is not None else None
        self.log(
            case, "system_event", "Transferred to human queue", summary or f"Escalated to human queue. Reason: {reason}", self.state["agent"],
            {"reason": reason, "priority": priority, "customer_id": f"cus_{customer['id']}", "order_id": order_shown, "created_new_case": created},
        )
        case |= {"assignee": HUMANS, "state": "under_review", "priority": max(case["priority"], priority, key=RANKS.index)}
        return answer(
            case_id=case["id"], case_number=f"CS{case['id']:08}", ticket_id=f"CS{case['id']:08}", customer_id=f"cus_{customer['id']}", order_id=order_shown,
            message="Your request has been escalated to a human agent", priority=priority, message_details=f"Escalation recorded in case and assigned to {HUMANS}",
        )
