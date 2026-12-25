"""Instacart, through the tools of OpenTabs' Instacart plugin.

The tools (connector.json, all 12) are those of plugins/instacart in https://github.com/opentabs-dev/opentabs at de9200b1
(version 0.0.88, MIT, see LICENSE), under the names OpenTabs' MCP server gives them. Changed here: the argument ``tabId``,
which names a browser tab, is left out. Instacart's own MCP server shows its tools only to partners
(docs.instacart.com/mcp_servers); of the other open connectors one has no licence file, and another searches only by the
name of a product.

As on Instacart there is a cart for each store, whose delivery minimum applies to it alone
(buehlers.instacart.com/help/section/360008724892/360043425071, read on 2026-12-25). The person chooses the delivery time
and pays in the browser: no tool places an order, and ``navigate_to_checkout`` only opens the carts.

The answers have the plugin's fields but for the pictures. The plugin drops what a shopper needs next, so these also say:

  * search: ``item_id``, store, size, price and stock of each product, and ``total_matches``, all that fit. Any word is enough,
    in the product's name, brand, size, section or description or the store's name. Those with more of the words come first,
    then those with them in the name, named just so, ending in them (whole milk is milk, milk chocolate is not) or in a section
    so named, then in the data's order. A query that has a store's whole name searches in that store only, unless another
    store sells something so named; one of no product, such as "grocery stores", lists the stores;
  * where the person is: ``retailers``, the stores and their delivery minimums;
  * a product's price and unit, a cart's prices and the sum of what is in stock, and an order's items and charges.

Not documented, and so ours:

  * a price is for one, or for one pound when ``quantity_type`` is lb; an order's line, whose pounds may be a fraction, is
    rounded to the cent, halves up;
  * one call changes the cart of one store, since it answers with one cart; ``quantity`` is what the cart then has, 999 at
    most. What is out of stock cannot be added. Taking out the last item deletes the cart;
  * a cart's ``item_count`` adds up the quantities, pounds too; an order's counts its different items;
  * an item id that is not sold is named in ``not_found``, and is an error when none of those asked for is;
  * "now" is midnight, at the start of the run's date. Times are the person's own, without a zone.

The data, all money in whole cents: ``user`` (``customer_since`` a month, 2021-04), ``addresses`` and ``address_id``, where
Instacart now delivers, ``zone_id``, and

  * ``shops``, those that deliver there: ``id``, ``retailer_id``, ``retailer_name``, maybe ``delivery_minimum``, and ``products``:
    ``id``, ``name``, ``size``, ``price``, ``quantity_type`` (each or lb), maybe ``brand``, ``section``, ``description``,
    ``regular_price`` when it is on sale, and ``in_stock`` false. Its item id is ``items_{shop}-{product}``;
  * ``carts``, at most one for a shop: ``id``, ``shop_id``, ``updated_at`` and ``items`` (``product_id``, ``quantity``);
  * ``orders``: ``id``, ``shop_id``, ``retailer_name``, ``status``, ``created_at``, ``items`` as they were charged (``product_id``,
    ``name``, ``quantity``, ``quantity_type``, ``price``), ``charges`` by name, such as a fee, tax, tip or a promotion below zero,
    and ``total``. A shop or product may since be gone. The person's number of orders is that of these. One that is
    ``scheduled`` or ``in_progress`` was made at most 30 days ago.
"""

import json
import re
from collections import Counter
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from apps import App, ToolError, hits, problem, terms

MOST_OF_ONE = 999
OPEN_DAYS = 30
# Words of a search that name no product.
IDLE = {
    *("a", "all", "an", "and", "at", "for", "from", "in", "me", "my", "near", "nearby", "of", "on", "or", "some", "the", "to", "with"),
    *("groceries", "grocery", "retailer", "retailers", "shop", "shops", "store", "stores", "supermarket", "supermarkets"),
}
# What a size or a product is also called.
ALIKE = {"gallon": "gal", "ounce": "oz", "pound": "lb", "quart": "qt", "pint": "pt", "liter": "l", "count": "ct", "barbecue": "bbq", "barbeque": "bbq"}

TEXT, SOME, FLAG = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "boolean"}
ID = {"type": "string", "pattern": "^[A-Za-z0-9_]{1,40}$"}
CENTS = {"type": "integer", "minimum": 1, "maximum": 100_000_00}
MOMENT = {"type": "string", "pattern": "^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}
UNIT = {"type": "string", "enum": ["each", "lb"]}


def of(items: dict[str, Any], **limits: int) -> dict[str, Any]:
    return {"type": "array", "items": items, **limits}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


PLACE = {"latitude": {"type": "number", "minimum": -90, "maximum": 90}, "longitude": {"type": "number", "minimum": -180, "maximum": 180}}
PRODUCT = shape(
    {"id": ID, "name": SOME, "size": TEXT, "price": CENTS, "quantity_type": UNIT},
    {"brand": SOME, "section": SOME, "description": SOME, "regular_price": CENTS, "in_stock": FLAG},
)
ORDER = shape({
    **{"id": ID, "shop_id": ID, "retailer_name": SOME, "status": {"type": "string", "enum": ["scheduled", "in_progress", "delivered", "canceled"]}, "created_at": MOMENT},
    "items": of(shape({"product_id": ID, "name": SOME, "quantity": {"type": "number", "exclusiveMinimum": 0, "maximum": MOST_OF_ONE}, "quantity_type": UNIT, "price": CENTS}), minItems=1),
    **{"charges": {"type": "object", "additionalProperties": {"type": "integer", "minimum": -100_000_00, "maximum": 100_000_00}}, "total": {"type": "integer", "minimum": 0}},
})
STATE = shape(
    {
        "user": shape({"id": ID, "email": SOME, "first_name": SOME, "last_name": SOME}, {"customer_since": {"type": "string", "pattern": "^20[0-9]{2}-(0[1-9]|1[0-2])$"}}),
        "addresses": of(shape({"id": ID, "street_address": SOME, "city_state": SOME, "postal_code": SOME, **PLACE}, {"apartment_number": SOME, "instructions": SOME}), minItems=1),
        **{"address_id": ID, "zone_id": ID},
        "shops": of(shape({"id": ID, "retailer_id": ID, "retailer_name": SOME, "products": of(PRODUCT)}, {"delivery_minimum": CENTS})),
    },
    {
        "carts": of(shape({"id": ID, "shop_id": ID, "updated_at": MOMENT, "items": of(shape({"product_id": ID, "quantity": {"type": "integer", "minimum": 1, "maximum": MOST_OF_ONE}}), minItems=1)})),
        "orders": of(ORDER),
    },
)


def dollars(cents: int) -> str:
    return f"{'-' if cents < 0 else ''}${abs(cents) // 100:,}.{abs(cents) % 100:02}"


def alike(text: str) -> str:
    return re.sub(rf"\b({'|'.join(ALIKE)})s?\b", lambda found: ALIKE[found[1].casefold()], text, flags=re.IGNORECASE)


def cost(line: dict[str, Any]) -> int:
    """What a line of an order was charged."""
    return int((line["price"] * Decimal(str(line["quantity"]))).quantize(Decimal(1), ROUND_HALF_UP))


def by_id(rows: list[dict[str, Any]], what: str, key: str = "id") -> dict[str, dict[str, Any]]:
    table = {row[key]: row for row in rows}
    if len(table) != len(rows):
        raise ValueError(f"{what}: two have the same {key}")
    return table


class Instacart(App):
    def check_state(self) -> None:
        if wrong := problem(STATE, self.state, "the data", {}):
            raise ValueError(wrong)
        state, self.now = self.state, f"{self.today}T00:00:00"
        self.shops, self.addresses = by_id(state["shops"], "shops"), by_id(state["addresses"], "addresses")
        self.products = {f"items_{shop['id']}-{key}": (shop, product) for shop in state["shops"] for key, product in by_id(shop["products"], f"shop {shop['id']}: products").items()}
        self.carts, self.orders = by_id(state.get("carts", []), "carts"), by_id(state.get("orders", []), "orders")
        by_id(state.get("carts", []), "carts", "shop_id")
        if state["address_id"] not in self.addresses:
            raise ValueError("address_id is not one of addresses")
        if state["user"].get("customer_since", "") > self.now:
            raise ValueError("user: customer_since is after the run's date")
        if wrong := [key for key, (_, product) in self.products.items() if product.get("regular_price", product["price"] + 1) <= product["price"]]:
            raise ValueError(f"products: regular_price must be more than price: {wrong}")
        for row in [*state.get("carts", []), *state.get("orders", [])]:
            if datetime.fromisoformat(when := row.get("created_at") or row["updated_at"]).isoformat() > self.now:
                raise ValueError(f"{row['id']}: {when} is after the start of the run's date")
            by_id(row["items"], f"{row['id']}: items", "product_id")
        names = {}
        for shop in state["shops"]:
            if names.setdefault(shop["retailer_id"], shop["retailer_name"]) != shop["retailer_name"]:
                raise ValueError(f"shop {shop['id']}: another shop with retailer_id {shop['retailer_id']} has another retailer_name")
        for cart in state.get("carts", []):
            if wrong := [line["product_id"] for line in cart["items"] if self.item_id(cart, line) not in self.products]:
                raise ValueError(f"cart {cart['id']}: not sold at shop {cart['shop_id']}: {wrong}")
        oldest = (datetime.fromisoformat(self.now) - timedelta(days=OPEN_DAYS)).isoformat()
        for order in state.get("orders", []):
            if order["status"] in ("scheduled", "in_progress") and order["created_at"] < oldest:
                raise ValueError(f"order {order['id']}: it is {order['status']}, but was made more than {OPEN_DAYS} days ago")
            if order["created_at"] < state["user"].get("customer_since", ""):
                raise ValueError(f"order {order['id']}: it is older than the user's customer_since")
            if wrong := [line["product_id"] for line in order["items"] if line["quantity_type"] == "each" and line["quantity"] % 1]:
                raise ValueError(f"order {order['id']}: a part of an item sold by each: {wrong}")
            if order["total"] != sum(map(cost, order["items"])) + sum(order["charges"].values()):
                raise ValueError(f"order {order['id']}: total must be the sum of its items' quantity x price and its charges")
            if order["shop_id"] in self.shops and self.shops[order["shop_id"]]["retailer_name"] != order["retailer_name"]:
                raise ValueError(f"order {order['id']}: retailer_name is not that of its shop")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """An optional argument left empty counts as not given."""
        needed = tool["inputSchema"].get("required", [])
        return {key: value for key, value in arguments.items() if key in needed or value is not None and value != ""}

    def item_id(self, row: dict[str, Any], line: dict[str, Any]) -> str:
        """The item id of a line of a cart or an order."""
        return f"items_{row['shop_id']}-{line['product_id']}"

    def shown_price(self, product: dict[str, Any]) -> dict[str, Any]:
        sale = {"on_sale": True, "regular_price": dollars(product["regular_price"])} if "regular_price" in product else {}
        return {"price": dollars(product["price"]), "quantity_type": product["quantity_type"], **sale, "in_stock": product.get("in_stock", True)}

    def shown_shop(self, shop: dict[str, Any]) -> dict[str, Any]:
        return {**{key: shop[key] for key in ("retailer_name", "retailer_id")}, "shop_id": shop["id"], **({"delivery_minimum": dollars(shop["delivery_minimum"])} if "delivery_minimum" in shop else {})}

    # The account.

    def instacart__get_current_user(self) -> dict[str, Any]:
        user = self.state["user"]
        since = f"Customer since {datetime.fromisoformat(user['customer_since'] + '-01'):%B %Y}" if "customer_since" in user else ""
        named = {key: user[key] for key in ("id", "email", "first_name", "last_name")}
        return {"user": {**named, "full_name": f"{user['first_name']} {user['last_name']}", "guest": False, "orders_count": len(self.orders), "customer_since": since}}

    def instacart__list_addresses(self) -> dict[str, Any]:
        empty = {"apartment_number": "", "instructions": ""}
        return {"addresses": [{**empty, **address, "is_current_delivery_address": address["id"] == self.state["address_id"]} for address in self.addresses.values()]}

    def instacart__get_location_context(self) -> dict[str, Any]:
        address = self.addresses[self.state["address_id"]]
        where = {"zone_id": self.state["zone_id"], **{key: address[key] for key in ("postal_code", "latitude", "longitude")}}
        return {"location": {**where, "retailer_count": len(self.shops), "retailers": [self.shown_shop(shop) for shop in self.shops.values()]}}

    # Products.

    def instacart__search_products(self, query: str, limit: int = 10) -> dict[str, Any]:
        if not terms(query):
            raise ToolError(f"query {json.dumps(query, ensure_ascii=False)} has no letters or digits to search for")
        words = [term for term in terms(alike(query)) if term.casefold() not in IDLE]
        # H-E-B is also asked for as heb.
        names = {key: f"{shop['retailer_name']} {''.join(filter(str.isalnum, shop['retailer_name']))}" for key, shop in self.shops.items()}
        named = {key for key, shop in self.shops.items() if any(hits(name, query) == len(terms(name)) > 0 for name in (shop["retailer_name"], names[key].split()[-1]))}
        asked = " ".join(words)
        if any(shop["id"] not in named and hits(asked, alike(product["name"]), product.get("brand", "")) == len(words) for shop, product in self.products.values()):
            named = set()
        if named:
            asked = " ".join(term for term in words if not any(hits(term, names[key]) for key in named))
        found = [{"term": shop["retailer_name"], "type": "retailer", **self.shown_shop(shop)} for key, shop in self.shops.items() if not words or key in named and not asked]
        ranked = []
        for item_id, (shop, product) in self.products.items() if words else ():
            if named and shop["id"] not in named:
                continue
            name, section = alike(product["name"]), product.get("section", "")
            texts = [name, section, *(alike(product.get(key, "")) for key in ("brand", "size", "description")), names[shop["id"]]]
            if (every := hits(asked, *texts)) or not asked:
                last = re.split(r",| (?:on|with|in|for) ", name)[0].split()[-1:]
                shown = {"term": product["name"], "type": "item", "item_id": item_id, "shop_id": shop["id"], "retailer_name": shop["retailer_name"], "brand": product.get("brand", ""), "size": product["size"], **self.shown_price(product)}
                ranked.append(((every, hits(asked, name), hits(name, asked) == len(terms(name)), hits(asked, *last), hits(asked, section), shown["in_stock"]), shown))
        found += [shown for _, shown in sorted(ranked, key=lambda row: row[0], reverse=True)]
        more = {"message": f"The best {limit} of {len(found)} are shown. The name of a store searches only there; more words put what has them all first."} if len(found) > limit else {} if found else {"message": "Nothing fits. Try other or fewer words."}
        return {"suggestions": found[:limit], "total_matches": len(found), **more}

    def instacart__get_product(self, item_ids: list[str], shop_id: str) -> dict[str, Any]:
        if shop_id not in self.shops:
            raise ToolError(f"Shop {shop_id} not found near the delivery address. search_products gives the shop_id of each product")
        shown, missing = [], []
        for item_id in dict.fromkeys(item_ids):
            shop, product = self.products.get(item_id, ({}, {}))
            if shop.get("id") != shop_id:
                missing.append(item_id)
                continue
            named = {key: product.get(key, "") for key in ("name", "brand", "size", "section", "description")}
            shown.append({"item_id": item_id, "product_id": product["id"], **named, "retailer_name": shop["retailer_name"], **self.shown_price(product)})
        if not shown:
            raise ToolError(f"Not sold at {self.shops[shop_id]['retailer_name']} (shop {shop_id}): {', '.join(missing)}. An item ID is items_{{shopId}}-{{productId}}, as search_products gives it")
        return {"products": shown, **({"not_found": missing} if missing else {})}

    # Carts.

    def cart(self, cart_id: str) -> dict[str, Any]:
        if (cart := self.carts.get(cart_id)) is None:
            raise ToolError(f"Cart {cart_id} not found. It may have been deleted or checked out.")
        return cart

    def shown_cart(self, cart: dict[str, Any], whole: bool = True) -> dict[str, Any]:
        shop, items, subtotal = self.shops[cart["shop_id"]], [], 0
        for line in cart["items"]:
            item_id = self.item_id(cart, line)
            product = self.products[item_id][1]
            total = line["quantity"] * product["price"]
            subtotal += total * product.get("in_stock", True)
            items.append({"id": f"{cart['id']}-{product['id']}", "item_id": item_id, "product_id": product["id"], "name": product["name"], "size": product["size"], "quantity": line["quantity"], **self.shown_price(product), "line_total": dollars(total)})
        return {
            **{"id": cart["id"], "item_count": sum(line["quantity"] for line in cart["items"]), "retailer_name": shop["retailer_name"], "retailer_id": shop["retailer_id"], "shop_id": shop["id"]},
            **({"cart_type": "grocery", "updated_at": cart["updated_at"], "items": items} if whole else {}),
            "estimated_subtotal": dollars(subtotal),
            "subtotal_note": "Items in stock, before fees, taxes and tip",
            **({"delivery_minimum": dollars(shop["delivery_minimum"])} if "delivery_minimum" in shop else {}),
        }

    def instacart__list_active_carts(self) -> dict[str, Any]:
        return {"carts": [self.shown_cart(cart, whole=False) for cart in self.carts.values()]}

    def instacart__get_cart(self, cart_id: str) -> dict[str, Any]:
        return {"cart": self.shown_cart(self.cart(cart_id))}

    def instacart__update_cart_items(self, updates: list[dict[str, Any]]) -> dict[str, Any]:
        if twice := [key for key, count in Counter(update["item_id"] for update in updates).items() if count > 1]:
            raise ToolError(f"Nothing was changed: given more than once: {', '.join(twice)}. quantity is the number the cart then has")
        if wrong := [update["item_id"] for update in updates if update["item_id"] not in self.products]:
            raise ToolError(f"Nothing was changed: not sold near the delivery address: {', '.join(wrong)}. An item ID is items_{{shopId}}-{{productId}}, as search_products gives it")
        shops = {self.products[update["item_id"]][0]["id"] for update in updates}
        if len(shops) > 1:
            raise ToolError("Nothing was changed: each store has a cart of its own, and one call changes one cart. These items are of the shops " + ", ".join(sorted(shops)))
        shop = self.shops[shops.pop()]
        cart = next((cart for cart in self.carts.values() if cart["shop_id"] == shop["id"]), None)
        lines = {line["product_id"]: line["quantity"] for line in cart["items"]} if cart else {}
        for update in updates:
            product, quantity = self.products[update["item_id"]][1], update["quantity"]
            had = lines.get(product["id"], 0)
            if not quantity and not had:
                raise ToolError(f"Nothing was changed: {product['name']} is not in the {shop['retailer_name']} cart")
            if quantity > MOST_OF_ONE:
                raise ToolError(f"Nothing was changed: a cart takes at most {MOST_OF_ONE} of one item, not {quantity}")
            if quantity > had and not product.get("in_stock", True):
                raise ToolError(f"Nothing was changed: {product['name']} is out of stock at {shop['retailer_name']}")
            lines[product["id"]] = quantity
        items = [{"product_id": key, "quantity": quantity} for key, quantity in lines.items() if quantity]
        if cart is None:
            while (cart_id := str(700_000_000 + self.new_number())) in self.carts:
                pass
            cart = {"id": cart_id, "shop_id": shop["id"], "updated_at": self.now, "items": items}
            self.state.setdefault("carts", []).append(cart)
        cart |= {"updated_at": self.now, "items": items}
        if not items:
            self.state["carts"].remove(cart)
        return {"cart": self.shown_cart(cart), **({} if items else {"message": "The cart is empty now, and was deleted."})}

    def instacart__delete_cart(self, cart_id: str) -> dict[str, Any]:
        self.state["carts"].remove(self.cart(cart_id))
        return {"success": True}

    def instacart__navigate_to_checkout(self) -> dict[str, Any]:
        carts = self.instacart__list_active_carts()
        if not carts["carts"]:
            raise ToolError("There is no cart to check out: all are empty")
        return {"success": True, **carts, "message": "The cart panel is open in the user's browser. No order has been placed: the user chooses the delivery time and pays there."}

    # Orders.

    def shown_order(self, order: dict[str, Any]) -> dict[str, Any]:
        return {**{key: order[key] for key in ("id", "status", "retailer_name", "created_at")}, "total": dollars(order["total"]), "item_count": len(order["items"])}

    def instacart__list_orders(self, first: int = 10, after: str | None = None) -> dict[str, Any]:
        orders = sorted(reversed(self.orders.values()), key=lambda order: order["created_at"], reverse=True)
        if after is not None and after not in self.orders:
            raise ToolError(f"after must be the end_cursor of an earlier answer, not {json.dumps(after, ensure_ascii=False)}")
        start = 0 if after is None else orders.index(self.orders[after]) + 1
        page, more = orders[start:start + first], len(orders) > start + first
        return {"orders": [self.shown_order(order) for order in page], "has_next_page": more, "end_cursor": page[-1]["id"] if more else ""}

    def instacart__get_order(self, order_id: str) -> dict[str, Any]:
        if (order := self.orders.get(order_id)) is None:
            raise ToolError(f"Order {order_id} not found. list_orders gives the ids of the orders")
        items = [{"item_id": self.item_id(order, line), **{key: line[key] for key in ("name", "quantity", "quantity_type")}, "price": dollars(line["price"]), "line_total": dollars(cost(line))} for line in order["items"]]
        charges = {name: dollars(cents) for name, cents in order["charges"].items()}
        return {"order": {**self.shown_order(order), "shop_id": order["shop_id"], "items": items, "items_subtotal": dollars(sum(map(cost, order["items"]))), "charges": charges}}
