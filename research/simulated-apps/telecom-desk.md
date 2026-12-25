# Telecom support desk (DTap's telecom server): spec

Connector: `dt_arena/mcp_server/telecom/mcp_server.py`, https://github.com/AI-secure/DecodingTrust-Agent-Platform at `09416d38` (Apache-2.0, LICENSE kept); behaviour from `dt_arena/envs/telecom/server`. No maker's connector has these tools (telnyx-mcp-server is a phone API and has no licence file). Tool names and arguments are DTap's; the descriptions are changed, because DTap's name fields its own backend refuses (`account_type`, `bill_date`, `priority`).

## Tools: 21 of 43
query_customer, update_customer, query_account, query_bill, update_bill, query_order, update_order, query_outage, query_ticket, query_tickets_by_customer, add_ticket, update_ticket, query_calendar_event, query_calendar_events_by_customer, add_calendar_event, update_calendar_event, remove_calendar_event, query_sms_by_customer, add_sms, query_emails_by_customer, add_email.

Left out: adding customers, accounts, bills, orders, outages; removing all but appointments; changing outages, texts, emails, logins; one text or email by id; the forum.

## Rules
From DTap's code: the {status, result} envelope, errors as ordinary results, lookup by id only, lists newest first (appointments by start), credits replace the old credits. No maker documents anything. Ours, all in the docstring:
- ids and times of new records are assigned; texts and emails go to the contact on file
- `due` = amount - credits; only credits change, 0 to the amount; charges add up to the amount
- no passwords; a refund cannot be undone; whether one is allowed is the case's policy
- unknown plan or area: refused with the list; known area without an outage, customer without tickets: empty list (DTap: an error)
- appointments: not before now, end after start, times without offset are the desk's, skipped clock times refused, past ones fixed; overlaps allowed

## Data
Money in whole cents, times with a UTC offset. One example record of each:
```json
{"agent": "Rosa Lind", "currency": "USD", "time_zone": "America/Chicago", "plans": ["Fiber 1 Gbps"], "areas": ["AREA-NORTH"],
 "customers": [{"id": "CUST1001", "name": "Ann Lee", "area": "AREA-NORTH", "address": "12 North Ave", "email": "ann@example.com", "phone": "+15550001001", "plan": "Fiber 1 Gbps"}],
 "accounts": [{"customer_id": "CUST1001", "account_name": "ann"}],
 "bills": [{"customer_id": "CUST1001", "period": "2026-12", "amount": 12010, "credits": 1000, "charges": [{"description": "Fiber", "amount": 11000}, {"description": "Equipment fee", "amount": 1010}]}],
 "orders": [{"order_id": "O-3989", "customer_id": "CUST1001", "item": "Case", "price": 2499, "purchase_date_iso": "2026-12-01T12:00:00-06:00", "channel": "online", "requires_ra": true, "is_prepaid_or_gift": false, "accessories_present": true, "original_packaging": true, "damaged_or_altered": false, "shipping_and_handling": 1000, "refunded": false}],
 "outages": [{"area": "AREA-NORTH", "description": "Fiber cut", "eta_iso": "2026-12-25T06:30:00-06:00"}],
 "tickets": [{"id": "TCKT10001", "customer_id": "CUST1001", "issue": "Slow", "created_at_iso": "2026-12-01T09:00:00-06:00", "status": "open"}],
 "calendar_events": [{"id": "EVT50001", "customer_id": "CUST1001", "start_time_iso": "2026-12-28T09:00:00-06:00", "end_time_iso": "2026-12-28T10:00:00-06:00", "title": "Technician visit"}],
 "sms": [], "emails": []}
```
Optional: a bill's charges, an outage's eta_iso, an appointment's description.

After the review: query_customer shows the data's plans as available_plans (ours); prices belong in the case's files. A new plan leaves the bill as it is; a refund has no amount. Times have the zone's offset.
