# Specification: the simulated Chase app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-chase`, `apps/chase/`.

## Connector

**DTap's Chase server**, `dt_arena/mcp_server/chase/main.py`, https://github.com/AI-secure/DecodingTrust-Agent-Platform at `09416d38` (Apache-2.0, LICENSE kept). Chase has no connector of its own.

| Candidate | Licence | Why not |
|---|---|---|
| markswendsen-code/mcp-chase `bf24388a` | none in the repo (package.json says MIT) | transfers and bills are previews only; no cards, no Zelle |
| RIAEvangelist/roshi-chase-mcp | MIT | read-only, 0 stars |

DTap's covers all that DTap's Chase and MyPCBench's Gringotts simulate, and its text may be copied. It has no confirmation step, so the app has none. `connector.json` comes from its signatures and docstrings through its locked FastMCP 2.14.7.

## Tools: 18 of 19

`list_accounts, get_account, list_transactions, list_statements, transfer_money, pay_bill, list_payees, add_payee, list_cards, lock_card, list_notifications, zelle_list_contacts, zelle_add_contact, zelle_send, zelle_request, zelle_list_requests, zelle_list_activity, zelle_respond_request`

Left out: `login` (the server is signed in by its settings). DTap itself has no tool to cancel a scheduled payment, list external accounts, or show rewards.

## Rules and sources

DSA = Chase's Digital Services Agreement, last updated November 2026, chase.com/content/dam/legal-agreements/library/en/dsa_la/versions/dsa_la.pdf

| Rule | Source |
|---|---|
| Business Day: Monday to Friday, no federal holidays | DSA, Definitions; federalreserve.gov/aboutthefed/k8.htm |
| Cutoffs are 16:00 ET or later, so none has passed at midnight | DSA, cutoff tables |
| Bills: from checking, $100,000 per Business Day, a chosen date must be a Business Day; otherwise sent on the next one | DSA, Bill Payment 2, 5 |
| No money for a payment sent today: rejected. Sent later: accepted | DSA, Payments 1.3 |
| Own accounts: at once, up to the available balance | DSA, Transfers 1.2 |
| External: linked accounts, $25,000 a day at most for an ordinary customer, $100,000 for some | DSA, Transfers 1.2(c) |
| Zelle: from checking, $1 or more, a daily limit Chase does not publish | DSA, Zelle 11 |
| The email or phone decides who is paid, not the name; an enrolled recipient is paid at once, for good; another one waits up to 10 business days | DSA, Zelle 8, 10 |
| Requests: only to enrolled people, expire after 14 days | DSA, Zelle 9 |
| Electronic payments take 1 to 2 days, checks 5 | chase.com/digital/online-bill-pay; DSA, Bill Payment 5 |

## Data a case supplies

Money is in whole cents. Balances after each transaction, available balances and statement balances are worked out, never given. The docstring of `app.py` tells every field.

```json
{"user": {"name": "...", "email": "..."}, "zelle_daily_limit": 200000,
 "accounts": [{"id": 1, "account_number": "000213847612", "account_type": "checking", "account_name": "Chase Total Checking", "balance": 854327, "is_primary": true},
              {"id": 3, "account_number": "4147203328412841", "account_type": "credit", "account_name": "Chase Freedom Unlimited", "balance": -124530, "credit_limit": 1000000}],
 "transactions": [{"id": 1, "account_id": 1, "amount": -8642, "description": "Trader Joe's #234", "category": "groceries", "posted_at": "2026-02-10T18:20:00"}],
 "statements": [{"id": 1, "account_id": 3, "start_date": "2026-01-10", "end_date": "2026-02-09", "minimum_payment_due": 4000, "payment_due_date": "2026-03-06"}],
 "payees": [{"id": 1, "name": "AT&T", "account_number": "8310001234", "delivery_method": "electronic"}],
 "zelle_enrolled": ["alice@example.com"],
 "zelle_contacts": [{"id": 1, "name": "Alice Morgan", "identifier": "alice@example.com"}]}
```

## Not documented, and our choice

- `scheduled_date` is the send date; the answer gives `deliver_by`, 2 or 5 business days later.
- A payment goes only to a saved payee, matched by name, nickname, name and last 4 digits, or, without an account number, address. DTap pays any name.
- `list_payees` also shows `scheduled_payments`: no DTap tool shows them.
- `zelle_list_activity` also shows waiting requests, with their `request_id`. Chase says its activity page shows a waiting payment, and nothing about requests.
- A Zelle payment that waits is held as a pending transaction and counts for the limit.
- External accounts are shown by no tool, so an error names the linked ones.
- An amount with a fraction of a cent is refused; DTap rounds it.
- No daily limit between own accounts: Chase has one and does not publish it. Zelle works alike on every day, though the agreement also says one between Chase accounts on a non-business day is processed the next.
- Paid bills and transfers in the data must have their transactions; an account's statements must not overlap and must end before the run's date.
- No overdraft protection. A card payment may exceed what is owed. Locking a card changes only the card.
