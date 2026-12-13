---
name: check-library-fines
description: Work out what a library patron really owes from their account's borrowing history and the library's fines page, with renewals, closed days, grace periods, caps and lost items.
---

# Checking a library account's fines

You get two things: the patron's borrowing history, exported from their library account, and the library's page on loans and fines, copied from its website. Each row of the history is one thing that happened on the account: an item checked out, renewed, returned or declared lost, or a payment. Take the loan periods, daily fines, maximums, grace period, processing fee and closing days from the fines page; the rules for using them are below. The history is everything the account has had, in date order. Work in whole cents.

## When an item is due

An item is due its format's loan period after the day it was checked out: a 21-day book checked out on March 2 is due March 23. If that day the library is closed (a weekday it is closed every week, or a holiday closure), the item is instead due on the next day the library is open.

A renewal starts a fresh loan period on the day of the renewal, not from the old due date: renewing that book on March 20 makes it due on April 10, again moved to the next open day if the library is closed then. An item can be renewed any number of times.

## Fines

An item's overdue days are the days the library is open after its due date, up to and including the day it came back. Days the library is closed don't count, and neither does the return day itself if the library was closed (a book drop return).

- If an item has no more overdue days than the grace period, it has no fine. Past the grace period, every overdue day is fined, the grace days included.
- The fine is the format's daily fine times the overdue days, but never more than the format's maximum per item.
- A format the page lists with no fines is never fined, however late.
- An item still checked out, and not declared lost, has no charge yet: fines are charged when it comes back.

## Lost items

An item declared lost is charged its replacement cost, given on the history's "Declared lost" row, plus the library's processing fee, instead of an overdue fine. If a lost item is returned later, the replacement cost is refunded but the processing fee is not, and the item is fined for its overdue days up to its return like any other item.

## Totals

An item's charge is everything charged for it. An item borrowed more than once has one charge, the sum over its loans. The charges are the sum over all items, payments are the sum of the history's payment rows, and what is owed is the charges less the payments.

## Output format

End your reply with `<answer>`, then one line per item with a charge above zero, in the order the items were first checked out, then the totals, then `</answer>`, each on a line of its own:

```
<answer>
31842005519273: 3.75
31842006620418: 29.99
Charges: 33.74
Paid: 10.00
Owed: 23.74
</answer>
```

An item line is the item's barcode exactly as in the history, a colon, then its charge. Amounts are dollars with exactly two decimals and no currency sign. If no item has a charge, the answer is only the three total lines.
