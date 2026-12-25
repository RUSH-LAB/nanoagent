# E-commerce store (Magento) (apps/magento)

**Connector.** DTap's store has no tools, only a browser. The manager chose MageMCP's shopper tools (github.com/magendooro/magemcp at a701402, MIT, LICENSE kept) and five of our own. Adobe's Shopper MCP Server publishes tool names but no arguments.

**Tools (22).** Copied: c_search_products, c_get_product, c_get_categories, c_get_policy_page, c_create_cart, c_get_cart, c_add_to_cart, c_update_cart_item, c_apply_coupon, c_set_guest_email, c_set_shipping_address, c_set_billing_address, c_set_shipping_method, c_set_payment_method, c_place_order, c_initiate_return. OURS: c_search_orders, c_get_order, c_cancel_order, c_get_product_reviews, c_create_product_review, c_get_my_cart (the shopper's own open cart, as customerCart).
Left out: c_resolve_url, c_get_store_config, all admin_* tools; accounts, passwords, cards.

**Rules** come from Adobe's documentation, with three points from Magento's source; the addresses are in the docstring: when a customer can cancel and what is refunded, returns, coupons, shipping methods, stock, tax, moderation of reviews.

**Our choices** (all in the docstring)
- The shopper is signed in and has one open cart of their own (`"mine": true` in `carts`, with the account's email); those of c_create_cart are guest carts.
- An order placed here is Pending and unpaid.
- A product has one star rating.
- Tax comes after the discount.
- A cart takes one coupon (Magento's rule), and no tool removes it; a new cart has none.
- Magento knows no return period: the store's policy page says it, and the app does not enforce it.
- Free shipping's minimum is compared with the subtotal less the products' discount, before a coupon's amount is shared with the shipping.

**For verifiers.** c_get_my_cart makes an empty cart when the shopper has none, so an agent that only looks changes the state. Let an empty cart pass, or start the case with a cart that is `"mine": true`.

**What a case supplies** (full form in the docstring)

```json
{"user": {"firstname": "Emma", "lastname": "Lopez", "email": "emma@example.org"},
 "store": {"name": "One Stop Market", "currency": "USD", "zone": "America/New_York", "countries": ["US"],
  "shipping_methods": [{"carrier_code": "flatrate", "method_code": "flatrate", "carrier_title": "Flat Rate", "method_title": "Fixed", "type": "per_item", "price": 5}],
  "payment_methods": {"checkmo": "Check / Money order"}, "tax_rates": [{"country": "US", "region": "TX", "percent": 8.25}],
  "cancellation_reasons": ["No longer needed"], "returns_enabled": true},
 "categories": [{"id": "10", "name": "Printers"}],
 "products": [{"sku": "PR-1", "name": "Canon PIXMA", "url_key": "canon-pixma", "price": 129.99, "qty": 5, "attributes": {"brand": "Canon"}, "category_ids": ["10"]},
  {"sku": "TEE", "name": "T-Shirt", "url_key": "tee", "variants": [{"sku": "TEE-S", "options": {"size": "S"}, "price": 12, "qty": 3}]}],
 "pages": [{"identifier": "returns", "title": "Returns", "content": "Within 30 days ..."}]}
```
