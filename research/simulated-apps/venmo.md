# Spec: apps/venmo

**Connector:** github.com/jeph/venmo v0.0.31, commit b659f39, MIT (5 stars). No official Venmo server exists. It was picked over aaymeloglu/venmo-mcp (MIT, 1 star), which has no balance or comments; the others have no licence or were withdrawn. The connector is a CLI whose MCP server has 25 tools; tools/list comes from its own snapshot file, unchanged. Licence kept.

**Tools (21 of 25):** balance, pay_options, pay_user; users_search/info; friends_list/add/remove; activity_list/info; activity_comments_list/add/remove; requests_list/info/create/accept/decline/cancel; transfer_options/out.
Cut: auth_status and the three reaction tools.
Not in the connector, so not here: reminders for a request, a feed of all friends' payments, changing a past payment's privacy.

**Rules** (help.venmo.com/cs/articles/…, read 2026-12-25)
- The balance pays when it covers the whole amount, and a bank or card cannot be chosen then; otherwise one bank or card pays all of it, and the chosen one becomes the default: vhel209, User Agreement.
- 3% from a credit card, nothing otherwise; 2.99% paid by the receiver of a goods-and-services payment: venmo.com/resources/our-fees.
- No cancelling a payment (vhel148), no paying oneself (vhel149), a note of 1 to 280 characters (vhel147).
- Audience public, friends or private, the more restrictive of the two people's; amounts seen by the two only; only friends comment: vhel351, vhel191.
- $60,000 sent a week (vhel188); $5,000 a bank transfer and $19,999.99 a week (vhel314), free, 1 to 3 business days (vhel299).
- The same person, amount and note within 10 minutes is refused; only private requests can be accepted: the connector's own README and errors.

**Data** (cents, UTC times): user, balance, on_hold?, payment_methods, users, friendships?, activity, requests, transfers. Example:
```json
{"user": {"id": "100", "username": "Sam-Lee", "display_name": "Sam Lee"}, "balance": 15000,
 "payment_methods": [{"id": "900", "name": "Venmo balance", "type": "balance"}, {"id": "901", "name": "Chase Checking", "type": "bank", "last_four": "1234", "is_default": true}],
 "users": [{"id": "201", "username": "Alice-Morgan", "display_name": "Alice Morgan", "friendship_status": "friend"}],
 "activity": [{"id": "301", "action": "pay", "actor": "100", "target": "201", "amount": 2500, "note": "Pizza", "audience": "friends", "created_at": "2026-02-08T19:00:00Z"}],
 "requests": [{"id": "401", "actor": "201", "target": "100", "amount": 4321, "note": "Electric bill", "audience": "private", "created_at": "2026-02-09T09:00:00Z", "status": "pending"}],
 "transfers": []}
```

**Not documented, my choice:** everyone is identity-verified; every payment settles at once; the clock stands still, so the 10-minute window lasts the whole run (a cancelled request may be made again, and a new note is not a repeat); one who may comment is a friend of either side or one of the two; an empty optional argument counts as left out; the plan gives the audience really used; only its author removes a comment; search matches any word in a username or name; instant transfers have no destination, as the tool cannot make them; the bank for a transfer is the default or only one.
