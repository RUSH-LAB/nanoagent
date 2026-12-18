---
name: refund-desk
description: Go through a store's support inbox and decide each refund request, finding the customer's order and applying the help center's refund policy to say who gets how much.
---

# Deciding refund requests from the support inbox

Customers write to the store's support inbox asking for their money back. For each of them you work out whether they get a refund and how much: read the thread, find the order they mean, look it up, read the refund policy that applies to each item, and apply it.

## The store's systems

The inbox, the order records and the help center are programs in this skill's `tools/` folder (the folder this SKILL.md is in). Run them with `python`, from the person's folder, your workspace, which holds the store's data in `.support/`:

- `python <skill folder>/tools/inbox.py list` lists every thread in the inbox, newest activity first: its id, its tag, the customer's email, its subject, how many messages it has and when the last one came in.
- `python <skill folder>/tools/inbox.py read <thread id>` shows every message of a thread, oldest first, as a mail client does, quoted replies and all.
- `python <skill folder>/tools/orders.py lookup <order number>` shows an order: when it was placed and delivered, its status, the shipping paid and each item with its category and price. It says so when there is no such order.
- `python <skill folder>/tools/helpcenter.py search <words>` lists the help center articles that match, and `python <skill folder>/tools/helpcenter.py article <slug>` shows one in full.

None of them changes anything. Never open, read, copy or edit anything in `.support/` yourself: it is the store's own data, and you see it only through these tools.

## How to go about it

1. List the inbox. Only threads tagged `refund` are yours to decide; leave the others (shipping, account and other questions) alone. Each refund thread is one customer's request.
2. Read the whole thread and find the order. An order number is written as `#` followed by five digits. Use the last order number the customer wrote themselves anywhere in the thread. Only the customer's own words count: text quoted from earlier messages and anything the store's staff wrote don't.
3. Look the order up. A request covers the whole order, every item in it.
4. Read the help center's general refund policy, the article `refunds`, and the refund article for each item's category, `refunds-<category>`. The category articles give each category's return window, restocking fee and whether it is final sale; the general article says how they are applied. Judge each item by its own category's article, together with the general article.
5. Decide. When there is no refund, the reason is the first of these that holds:
   - `order not found`: the order number the customer gave isn't in the store's records;
   - `already returned`: the order's status is `returned`;
   - `not eligible`: no item of the order can be refunded under the policy.

   Otherwise the refund is the total the policy gives for the order, in dollars and cents.

## Output format

In the reply, say what you decided for each customer and why. End the reply with `<answer>` on a line of its own, then one line for each thread tagged `refund`, in any order, then `</answer>` on a line of its own. Each line is the customer's email address as the inbox lists it, a colon, and either `refund $` with the amount to two decimals, or `no refund` with the reason in parentheses, exactly one of `order not found`, `already returned` or `not eligible`:

```
<answer>
jane.doe@example.com: refund $61.20
sam.lee@example.net: no refund (not eligible)
</answer>
```
