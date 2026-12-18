---
name: audit-royalties
description: Check a year of a book's royalty statements against the publishing contract and work out what the author should have been paid, what was paid and the difference.
---

# Auditing a year of royalty statements

An author, or someone handling their affairs, thinks the publisher may have paid the wrong royalties on a book for a year. You go through that year's quarterly statements in the publisher's author portal, recompute what each one should have said from the contract, and tell them what should have been paid, what was paid and the difference.

## The portal

The publisher's author portal is the program `tools/portal.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python` from the person's folder, your workspace, which holds the portal's data in `.portal`:

- `python <skill folder>/tools/portal.py contract` prints the royalty clauses of the publishing contract, with Schedule A: each format's royalty basis (retail list price or net receipts) and rate or rates, the hardcover escalation tiers, the deep-discount threshold and rate, the cap and release period of the reserve against returns, and the advance.
- `python <skill folder>/tools/portal.py statements` lists every royalty statement: its period (such as `2025-Q2`), the date it was issued, whether it is the `original` or a `reissued` one, and the amount it says is payable.
- `python <skill folder>/tools/portal.py statement <period>` prints one statement in full, the latest version of that period. Add `--version original` or `--version reissued` to see a particular version.
- `python <skill folder>/tools/portal.py payments` lists the payments made on the account: the date, the period each was for, and the amount.

The portal only shows things; it changes nothing. Never open, read, copy or edit anything in `.portal` yourself: it is the portal's own data.

## What to take as given

On the statements, the copies sold and returned, list prices, net receipts, discounts, reserve held and the balance brought forward are correct. The publisher's royalties, rates applied, reserve released, balances and amounts payable are what you are checking: recompute them, and never take them from the statements. The payments list is what was actually paid.

## The rules

The year is the four quarterly periods of the statements in question. Where a period has a reissued statement, use the reissued one and ignore the original.

**Royalties, for each format in each period:**

- Net copies are gross copies minus returns. They can be negative, which makes the royalty a debit.
- A line the statement shows with a discount at or above the contract's deep-discount threshold is a deep-discount line, in any format. It earns the contract's deep-discount rate on its net receipts, and its copies never count toward the hardcover tiers. Every other line is a regular line.
- A regular line on a list-price basis earns the rate × the list price × net copies; on a net-receipts basis, the rate × net receipts.
- The hardcover tiers follow the life-to-date net copies of the regular hardcover line, from first publication. A period's hardcover royalty is the tiered royalty on the life-to-date count at the end of the period minus the tiered royalty on the count at its start. So a period that crosses a tier boundary is paid partly at each rate, and copies returned are debited at the rate of the tier they fall back through.
- Round each line's royalty to the cent, half up. A period's royalties are the sum of its lines' royalties.

**Reserve against returns.** In each period the publisher may hold back at most the contract's cap: that percentage of the period's royalties on print formats (every hardcover and paperback line, deep-discount lines included), rounded to the cent, half up; nothing if those royalties are zero or less. A reserve held above the cap counts only up to the cap. Each period's allowed reserve is released in full in the period the contract names (for example, two periods later); a release that falls after the year is not part of it.

**The balance.** Start from the balance brought forward on the year's first statement, which is negative while the advance is unearned. For each period in order:

balance = previous balance + the period's royalties − its allowed reserve + the reserve released in it

If the balance is positive, all of it is payable for that period and the balance becomes zero. Otherwise nothing is payable for the period and the balance carries to the next one.

**The totals.**

- Should have been paid: the sum of the amounts payable for the year's periods, as you computed them.
- Paid: the sum of the payments made for the year's periods, whenever they were made, corrections included. Payments for other periods don't count.
- Owed: should have been paid − paid. It is negative if the author was overpaid.

## Output format

In the reply, explain what you found, period by period. End the reply with `<answer>` on a line of its own, then these three lines, then `</answer>` on a line of its own:

```
<answer>
Should have been paid: $12,345.67
Paid: $12,000.00
Owed: $345.67
</answer>
```

Each amount is in dollars with exactly two decimals; the thousands separators are optional. A negative Owed has a minus sign before the dollar sign, as in `Owed: -$1,234.56`.
