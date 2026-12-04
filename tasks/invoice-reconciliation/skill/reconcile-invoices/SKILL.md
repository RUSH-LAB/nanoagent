---
name: reconcile-invoices
description: Reconcile invoices against their payments and refunds and save what is still owed on each invoice, in cents, as balances.csv.
---

# Reconcile invoices

1. Work in whole cents throughout (convert dollar amounts, e.g. $89.99 is 8999), never floating-point dollars.
2. For each invoice: balance = its charge minus the sum of all its payments. Payments are signed: a refund or chargeback is a negative payment, so it adds back to the balance.
3. A negative balance (an overpayment) is valid: keep it negative. A fully paid invoice has balance 0. An invoice with no payments owes its whole charge.
4. Every invoice appears exactly once, even zero-charge and fully paid ones; never add, drop or merge invoice ids.

## The result

Save `balances.csv` in the working folder with the header

```
invoice_id,balance_cents
```

and one row per invoice, the id exactly as given, the balance as a whole number of cents (e.g. `-950`), rows sorted by invoice id compared as text, character by character (so `100` comes before `12`, and `12` before `7`).
