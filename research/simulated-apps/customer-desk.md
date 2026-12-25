# apps/customer-desk: a store's customer service desk

Source of the tools: DTap, dt_arena/mcp_server/customer_service/main.py at 09416d38703462039f7fd53efc7f1910bd39ff62, Apache-2.0. No maker's connector has them. Form: FastMCP 2.14.7.

**Built, 25:** search_customers, list_orders, get_order, get_shipment, list_products, list_guidelines, create_case, list_cases, get_case, get_case_activities, add_case_note, set_case_state, cancel_order, update_shipping_address, modify_customer_address, create_return, exchange_order_items, refund_order, list_refunds, grant_store_credit, list_store_credits, list_subscriptions, pause_subscription, cancel_subscription, transfer_to_human.

**Left out, 15:** get_customer, lookup_customer_by_email, find_customer_by_email, find_customer_by_name_zip (search_customers finds the same); get_customer_orders (list_orders); get_product (list_products gives its fields); get_guidelines (list_guidelines gives each whole); create_case_activity (add_case_note); list_returns, list_exchanges (get_order shows them, and the refunds); get_subscription (list_subscriptions); modify_order_items, modify_order_payment, resume_subscription, update_subscription_address (rarer changes, for the limit of 25).

**Rules and their sources, and the choices where nothing settles it:** app.py's docstring.

**Policy is never enforced:** return window, non-returnable products, refund and credit limits, a manager's denial, commitment of a subscription. It is data: `guidelines`, `returnable`, `manager_approval`, `metadata`.

**Data, one example:** `{"agent": "dana.lee", "customers": [{"id": 1, "name": "José Díaz", "email": "jose@example.com", "created": "2026-01-05T10:00:00"}], "products": [{"id": 1, "title": "Mug", "variants": [{"id": 1, "sku": "MUG", "price": 1999, "inventory": 9}]}], "orders": [{"id": 1, "customer": 1, "status": "delivered", "created": "2026-11-02T09:00:00", "total": 1999, "payment_status": "captured", "address": {"name": "José Díaz", "line1": "1 Elm St", "city": "Austin", "state": "TX", "zip": "78701", "country": "US"}, "items": [{"id": 1, "variant": 1, "qty": 1, "unit_price": 1999}], "payments": [{"id": 1, "method": "card", "status": "captured", "amount": 1999}], "shipments": [], "refunds": [], "returns": [], "exchanges": [], "metadata": {}}], "subscriptions": [], "store_credits": [], "cases": [], "guidelines": [{"type": "returns", "markdown": "Returns within 30 days of delivery."}]}`
