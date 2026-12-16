---
name: check-deductions
description: Work out which of a landlord's deposit deductions are fair from the check-in and check-out reports, the emails and the scheme's guidance.
---

# Checking deposit deductions

A tenant has been told what will be taken from their deposit. Judge each deduction on the landlord's list and work out
what the tenant should get back. Claims are often wrong in ordinary ways, so check every one against the paperwork
and do not take the landlord's description of an item on trust.

## Judging one claim

Apply these in order. The first that fits decides it.

1. The item is not on the check-in report: nothing is owed.
2. The emails show the landlord or agent agreed to the change (for example, permission to hang pictures): nothing is
   owed.
3. The tenant reported the fault by email before the check-out date and it was not the tenant's doing: nothing is owed.
4. The condition at check-out is no worse than at check-in: nothing is owed. Conditions run New, Good, Fair, Poor,
   from best to worst.
5. The condition is worse by one step only and the tenancy lasted 12 months or more: that is fair wear and tear, and
   nothing is owed.
6. Cleaning is owed only if the check-in report says the place had been professionally cleaned and the check-out
   report says it was not left clean. If it is owed, the amount claimed is allowed, up to the guidance's cleaning cap.
7. Otherwise the item's value has to be written down for its age. The guidance gives each kind of item's replacement
   cost and lifespan in years. The age is in whole years from the month it was installed to the month of check-out.
   The most that can be charged is the replacement cost times (lifespan minus age) divided by lifespan, never below
   zero, rounded to the nearest pound with halves rounded up. The amount allowed is the smaller of that and the claim.

The tenancy's length is from the check-in date to the check-out date.

## Output format

End your reply with `<answer>`, then one line per claim in the order of the landlord's list, then a last line, then
`</answer>`, each tag on a line of its own.

- A claim line is `item | £amount allowed`, with the item named as the landlord's list names it and the amount in
  whole pounds, such as `Lounge carpet | £0`.
- The last line is `returned | £amount`: the deposit less every amount allowed.

For example:

<answer>
Lounge carpet | £0
Kitchen blind | £24
returned | £1176
</answer>
