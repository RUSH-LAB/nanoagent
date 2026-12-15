---
name: reconcile-invoices
description: Reconcile a business's invoices against the payments received and give the balance left on every invoice, refunds and overpayments included.
---

# Reconcile invoices against payments

The person gives you two exports from their accounting or billing system: `invoices.csv`, one row per invoice
(`Invoice`, `Customer`, `Date`, `Amount`, the amount billed), and `payments.csv`, one row per payment received
(`Date`, `Invoice`, `Customer`, `Method`, `Amount`). Work out what is left to pay on every invoice.

Sometimes the payments come in more than one file, such as an export per quarter or a later file of corrections, and
some systems give each payment a `Reference` of its own. Use all the files the person gives you.

## The rules

1. **Balance**: an invoice's balance is its billed amount minus the sum of the amounts of all its payment rows.
   Without references, every row is a payment of its own, even when two rows look the same.
2. **Refunds, deposits and credit transfers**: all of them are payment rows, and the sign of the amount says what a
   row does to the invoice it names. A positive amount, such as a deposit or a credit moved in from another invoice,
   lowers the balance. A negative amount, such as a refund sent back to the customer or a credit moved out to another
   invoice, raises it again; never count it as money received. A deposit counts even when it was received before the
   invoice's date.
3. **Overpayments**: when a customer paid more than the invoice, the balance is negative (a credit the customer
   holds). Report it as the negative number it is, not as zero.
4. **Every invoice**: report every invoice in `invoices.csv` once, including those fully paid (balance 0.00), those
   with no payment at all, and those billed at 0.00.
5. **Exact money**: work in whole cents, never in floating-point dollars, so the sums come out exact.
6. **Invoice numbers**: copy each invoice number exactly as `invoices.csv` writes it, leading zeros included.
7. **References**: when payments have a `Reference`, it says which payment a row is. The same reference in two exports
   is one payment, counted once. Different references are different payments, even when everything else matches.
8. **Corrections**: a row in a file of corrections replaces the whole payment with the same reference: its date,
   invoice and amount. Never add the two together.
9. **Other invoices**: leave out payments for invoices that aren't in `invoices.csv`.

## Output format

Explain briefly what you found, then end your reply with `<answer>` on a line of its own, then one line per invoice
in the order of `invoices.csv`, then `</answer>` on a line of its own. Each line is the invoice number, a space, and
its balance in dollars with exactly two decimals, a minus sign before a negative balance and no currency sign or
thousands separator. For example:

```
<answer>
B-100 0.00
B-101 1250.40
B-102 -15.00
</answer>
```
