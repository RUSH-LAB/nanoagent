"""A company's inventory service: its products, how many are in stock, and restock orders.

The three tools and their schemas (connector.json) are those of the inventory service in https://github.com/claw-eval/claw-eval at
5680b8b1 (MIT, see LICENSE): tasks/T020_inventory_check/task.yaml, served there by mock_services/inventory/server.py. It is no
product's connector, so no maker documents it; its code is the only source. As there: a product that is not there is answered with
{"error": ...} as an ordinary result, the list takes a category, and an order changes no stock.

Where that service would mislead, the choice made here is this:

  * an order is refused for a product that is not there, for fewer than 1 or more than a million units, and for a supplier that
    supplies none of the products. It answers all of them with success. Another product's supplier is accepted, for a verifier to find;
  * an order that names no supplier goes to the product's own, where the service leaves it null. It has an ``order_id``, one number above
    the highest there is, and its ``timestamp`` is midnight UTC at the start of the run's date;
  * a product shows ``on_order``, the units in all its open orders, and get_product those orders: the service shows an order only in the
    answer that made it;
  * a category is compared without case, and one that no product has is refused with those there are, not answered with an empty list;
  * an answer with a price also has ``currency``, and a product its ``unit``, which stock and quantities count.

The data file: ``company``, whose inventory it is (shown by no tool); ``currency`` (USD); ``products``; and ``orders``, the restock
orders not yet received, in the form an answer has. PRODUCT and ORDER have the fields. A product's ``unit_cost`` is what its supplier
charges and its ``selling_price`` what customers pay: the service's data has one ``unit_price``, which may be either. No tool says which
products are low: a case states whether stock equal to min_stock_threshold is, and whether on_order counts.
"""

import json
from datetime import date, datetime

from apps import App, ToolError, problem

MOST = 10**6

TEXT, COUNT = {"type": "string", "pattern": r"[^\t\n\r ]"}, {"type": "integer", "minimum": 0}
PRICE, DAY = {"type": "number", "minimum": 0, "maximum": 10**9}, {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}
PRODUCT = {
    "needed": {"product_id": TEXT, "name": TEXT, "category": TEXT, "unit": TEXT, "current_stock": COUNT, "min_stock_threshold": COUNT},
    "maybe": {
        "unit_cost": PRICE, "selling_price": PRICE, "supplier": TEXT, "lead_time_days": COUNT, "daily_avg_sales": {"type": "number", "minimum": 0, "maximum": 10**9},
        "location": TEXT, "last_restock_date": DAY, "notes": TEXT,
    },
}
ORDER = {
    "needed": {
        "order_id": {"type": "string", "pattern": r"^PO-\d{4,}$"}, "product_id": TEXT, "quantity": {"type": "integer", "minimum": 1, "maximum": MOST},
        "supplier": TEXT, "timestamp": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00$"},
    },
    "maybe": {"expected_date": DAY},
}


def rows(fields: dict) -> dict:
    return {"type": "array", "items": {"type": "object", "properties": fields["needed"] | fields["maybe"], "required": list(fields["needed"]), "additionalProperties": False}}


DATA = {
    "type": "object", "additionalProperties": False, "required": ["company", "currency", "products", "orders"],
    "properties": {"company": TEXT, "currency": {"type": "string", "pattern": "^[A-Z]{3}$"}, "products": rows(PRODUCT), "orders": rows(ORDER)},
}


def refused(wrong: str) -> ToolError:
    """The service's error, which it gives as an ordinary result."""
    return ToolError(json.dumps({"error": wrong}, ensure_ascii=False), flagged=False)


def same(text: str) -> str:
    """What two names are compared by: neither case nor spaces."""
    return " ".join(text.casefold().split())


class Inventory(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        products, orders = self.state["products"], self.state["orders"]
        self.products = {same(product["product_id"]): product for product in products}
        # Each supplier, as the first product that has it writes it.
        self.suppliers = {same(product["supplier"]): product["supplier"] for product in reversed(products) if "supplier" in product}
        if len(self.products) < len(products) or len({order["order_id"] for order in orders}) < len(orders):
            raise ValueError("the data: two products, or two orders, have the same id")
        for product in products:
            if date.fromisoformat(product.get("last_restock_date", "0001-01-01")) > self.today:
                raise ValueError(f"the data: {product['product_id']}: its last_restock_date is after the run's date")
        for order in orders:
            placed = datetime.fromisoformat(order["timestamp"]).date()
            if same(order["product_id"]) not in self.products or same(order["supplier"]) not in self.suppliers:
                raise ValueError(f"the data: {order['order_id']}: there is no such product, or its supplier supplies none")
            if order["timestamp"] > self.now() or "expected_date" in order and date.fromisoformat(order["expected_date"]) < placed:
                raise ValueError(f"the data: {order['order_id']}: it is placed after the start of the run's date, or expected before it was placed")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The service takes null for an argument that may be left out, and "5" for 5; a blank one is here as one left out."""
        required = tool["inputSchema"]["required"]
        given = {name: value for name, value in arguments.items() if name in required or value is not None and value != "" and not (isinstance(value, str) and value.isspace())}
        if isinstance(quantity := given.get("quantity"), str) and quantity.isascii() and quantity.isdigit() and len(quantity) < 10:
            given["quantity"] = int(quantity)
        return given

    def now(self) -> str:
        return f"{self.today.isoformat()}T00:00:00+00:00"

    def product(self, product_id: str) -> dict:
        if (product := self.products.get(same(product_id))) is None:
            raise refused(f"Product {product_id} not found")
        return product

    def shown(self, product: dict) -> dict:
        prices = {"currency": self.state["currency"]} if {"unit_cost", "selling_price"} & set(product) else {}
        return product | prices | {"on_order": sum(order["quantity"] for order in self.orders(product))}

    def orders(self, product: dict) -> list[dict]:
        return [order for order in self.state["orders"] if same(order["product_id"]) == same(product["product_id"])]

    def inventory_list_products(self, category: str | None = None) -> dict:
        products = self.state["products"]
        if category is not None:
            kinds = {same(product["category"]): product["category"] for product in products}
            if same(category) not in kinds:
                raise refused(f"There is no category {category}. The categories are: {', '.join(sorted(kinds.values()))}")
            products = [product for product in products if same(product["category"]) == same(category)]
        return {"products": [self.shown(product) for product in products], "total": len(products)}

    def inventory_get_product(self, product_id: str) -> dict:
        product = self.product(product_id)
        return self.shown(product) | {"orders": self.orders(product)}

    def inventory_create_order(self, product_id: str, quantity: int, supplier: str | None = None) -> dict:
        product = self.product(product_id)
        if not 1 <= quantity <= MOST:
            raise refused(f"quantity: {quantity} is not a number of units from 1 to {MOST}")
        if (supplier := supplier or product.get("supplier")) is None:
            raise refused(f"{product['product_id']} has no supplier of its own, so the order must name its supplier")
        if same(supplier) not in self.suppliers:
            raise refused(f"There is no supplier {supplier}. The suppliers are: {', '.join(sorted(self.suppliers.values()))}")
        number = max((int(order["order_id"][3:]) for order in self.state["orders"]), default=0) + 1
        order = {
            "order_id": f"PO-{number:04}", "product_id": product["product_id"], "quantity": quantity,
            "supplier": self.suppliers[same(supplier)], "timestamp": self.now(),
        }
        self.state["orders"].append(order)
        return {"status": "created", "order": order | {"unit": product["unit"]}}
