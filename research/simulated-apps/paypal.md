# Simulated app: PayPal (`apps/paypal/`), branch `app-paypal`

**Connector.** PayPal's own agent toolkit, github.com/paypal/agent-toolkit at a3aa963960caf32912691a759879a8ce7a6018b2 (`@paypal/agent-toolkit` 1.11.0, Apache-2.0, kept as `LICENSE`).
Its MCP server's tool list is in the source, so no account was needed. `connector.json` has 24 of its 48 tools, copied; the only change: `start_date`/`end_date` of `list_transactions` have no default (the original computes it at listing time).

**Tools.** Invoices: create_invoice, list_invoices, get_invoice, send_invoice, send_invoice_reminder, cancel_sent_invoice, delete_invoice, search_invoicing, record_payment_for_invoice.
Orders and refunds: create_order, get_order, pay_order, create_refund. Disputes: list_disputes, get_dispute, accept_dispute_claim.
Shipments: create_, get_, update_shipment_tracking. Transactions: list_transactions. Subscriptions: list_subscription_plans, show_subscription_plan_details, show_subscription_details, cancel_subscription.
Left out: get_refund (get_order and list_transactions show refunds), update_invoicing, recurring series, scheduled reminders, conditional rules, QR code, next invoice number, record_refund_for_invoice, creating/updating products, plans and subscriptions, insights.

**Rules, all from PayPal** (paypal-rest-api-specifications at 1d6f9b9e, Apache-2.0, and developer/help pages read 2026-12-25; the app's docstring names the source of each)
- Send: a future date schedules, otherwise sent at once; again has no effect. 2 reminders a day, only SENT/PARTIALLY_PAID. Cancel only a sent invoice with no payment; delete only draft/scheduled. A recorded payment is at most the amount due. Tax after discount.
- An order needs the payer's approval, then is captured once. Tax per unit, rounded, times quantity must be the order's tax.
- Refund: at most what is left, all of it by default, within 180 days, same currency, fees not returned, no partial refund while a dispute is open. Accepting a claim refunds the disputed amount and closes the dispute for the buyer.
- Transactions: 31 days at once, 3 years back. Subscriptions: only ACTIVE/SUSPENDED can be cancelled.

**Data of a case.** `user` {name, email, merchant_id} and any of: transactions, orders, invoices, disputes, shipments, plans, subscriptions. Money in the currency's smallest unit. Example (loads as it is):
```json
{"user": {"name": "Maria Lopez", "email": "maria@lopezceramics.com", "merchant_id": "7QH3L8M2KVN4C"},
 "orders": [{"id": "5O190127TN364715T", "create_time": "2026-01-20T15:00:00Z", "status": "COMPLETED", "currency_code": "USD",
   "items": [{"name": "Mug, blue", "quantity": 2, "unit_amount": 4000, "tax": 330}], "payer": {"name": "Ana Ruiz", "email_address": "ana@example.com"}, "capture_id": "4MU12345AB678901C"}],
 "transactions": [{"id": "4MU12345AB678901C", "time": "2026-01-20T15:02:11Z", "event_code": "T0006", "amount": 8660, "fee": 351, "currency_code": "USD", "status": "S",
   "reference_id": "5O190127TN364715T", "reference_type": "ODR"}],
 "invoices": [{"id": "INV2-AAAA-0002-BBBB-CCCC", "invoice_number": "LC-0042", "status": "SENT", "currency_code": "USD", "invoice_date": "2026-01-15", "due_date": "2026-02-01",
   "primary_recipients": [{"billing_info": {"business_name": "Hill Café", "email_address": "dana@hillcafe.com"}}],
   "items": [{"name": "Cups", "quantity": "12.5", "unit_amount": 999, "discount": {"percent": "10"}}], "shipping_cost": 1200, "create_time": "2026-01-15T12:00:00Z", "sent_time": "2026-01-15T12:05:00Z"}]}
```
Checked together: order and its payment, invoice status and its payments and refunds, refunds and their payment, dispute and its payment, subscription, its plan and its payments, shipment and payment times, an invoice's emails and its status.
After a run a verifier reads the state: new T1107 transactions, invoice `status`, `payments` and `notices` (emails, with the note given), dispute `outcome`/`accept_note`, shipments, subscription `status_change_note`.

**Undocumented, our choice**
- Times UTC, now = midnight. The balance is not kept, so no refund fails for lack of money. A full refund closes an open dispute; no dispute fee.
- One recipient an invoice; no due date on new ones (the tool takes none); duplicate numbers refused; UNPAID and MARKED_AS_PAID never occur, and searching only for those is refused with the statuses there are.
- Invoice searches match parts of a text without case, accents or punctuation; list order; a range with one end is refused (the toolkit silently ignores it).
- A transaction range over 31 days is refused (the toolkit silently shortens it). A search by ID ignores the status.
- A PayPal payment refunded even in part cannot be recorded on an invoice; a payment may be dated before its invoice (a deposit).
- An optional argument left empty, at any depth, counts as not given (the toolkit does so for some).
- What is still due on a PARTIALLY_REFUNDED invoice can be recorded, and the status stays; it cannot be reminded or cancelled. An invoice whose payments were all refunded takes no more.
- Refused by name: tips, theme colour and paying by bank on an invoice; searching invoices by payment or creation time. Lengths of texts and forms of phone numbers are not checked beyond the tool's schema.
- The note of accept_dispute_claim takes no spaces (the toolkit's pattern): cases never ask for a worded one.
- Errors give the reason and the right form, never an action others would see.
- An order whose per-unit tax does not add up is refused, with the advice to give the tax as its own item: a verifier checks the total and the goods, not `tax_total` or the number of items.
- `notes` of an order are refused (the toolkit drops them). 34 of PayPal's 810 carriers are taken, the others refused.
- Failure messages are not cut at 200 characters as in the toolkit, and may say what to do instead.
