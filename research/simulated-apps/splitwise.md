# Spec: apps/splitwise

**Connector:** github.com/tarunn2799/splitwise-mcp, commit b171aa9, MIT (24 stars, the most used). No official Splitwise server exists. Others looked at: hubshashwat (MIT, 4), chrischall (MIT, 3), trustxai (Apache-2.0, 2); none has a settle-up tool either. The repo has no tools/list file, so `connector.json` was derived from its signatures and docstrings with FastMCP 3.4.17 (its bodies dropped, never run). Licence kept.

**Tools (24 of 27):** get_current_user, get_user; create/get/update/delete/restore_expense, get_expenses; get_groups, get/create/delete_group, add_user_to_group, remove_user_from_group; get_friends, get/create/delete_friend; resolve_friend/group/category; create_comment, delete_comment; get_categories.
Cut: get_notifications, get_currencies, get_comments (get_expense has them).
Not in the connector, so not here: a settle-up tool, undeleting a group, currency conversion, switching Simplify Debts later.

**Rules** (API = github.com/splitwise/api-docs 7d3490d, no licence, so cited and not copied; kb = kb.splitwise.com; read 2026-12-25)
- Shares give what each paid and owes, two decimals; an equal split needs a group and the owner pays; shares in an update replace all: API.
- Categories must be subcategories, currencies from the list; both lists are the ones Splitwise's API gives without a key: API.
- Anyone in the expense or its group sees, edits, deletes and restores it: kb groups/can-i-prevent-group-members-…, balances-and-expenses/how-can-i-restore-a-deleted-expense.
- Simplify Debts never changes a total, each currency apart: kb balances-and-expenses/what-is-simplify-debts.
- No removal with a balance other than zero: API remove_user_from_group. Deleting a group destroys its expenses: API delete_group.

**Settling up:** an expense the payer has paid and the other person owes in full. The balances end the same; it is not marked as a payment.

**Data** (cents, UTC times): user, users, groups, expenses. Balances are worked out. Example:
```json
{"user": {"id": 1, "first_name": "Sam", "last_name": "Lee", "email": "sam@example.com", "default_currency": "USD"},
 "users": [{"id": 2, "first_name": "Anna", "email": "anna@example.com"}],
 "groups": [{"id": 10, "name": "Lisbon trip", "group_type": "trip", "simplify_by_default": true, "members": [1, 2], "updated_at": "2026-01-02T00:00:00Z"}],
 "expenses": [{"id": 100, "group_id": 10, "description": "Dinner", "cost": 9000, "currency_code": "USD", "category_id": 13, "date": "2026-02-01T20:00:00Z", "created_at": "2026-02-01T20:05:00Z", "created_by": 1,
               "shares": [{"user_id": 1, "paid": 9000, "owed": 3000}, {"user_id": 2, "paid": 0, "owed": 6000}]}]}
```

**Not documented, my choice:** leftover cents go one each to the first members in the group's order; every currency has two decimals; a new cost needs new shares; a change that would give a debt to somebody no longer in the group is refused; get_expenses is newest date first, bounds included, deleted ones listed with deleted_at (as trustxai's client finds); simplified debts pair equal and opposite balances, then the largest with the largest; a repeating expense is not posted during a run; the resolve tools' scores. The full list is in the docstring.
