---
name: pick-vendors
description: Pick the best set of data vendors to buy under a budget and a limit on how many vendors, so every needed kind of data is covered, by the team's scores.
---

# Pick the best set of data vendors

You get the vendors on the shortlist, each with an annual cost, a score the team gave it, the kinds of data it covers and whether legal has approved its license, plus the budget, the most vendors allowed and the kinds of data needed. The shortlist comes in the message or as an export from a procurement tool or vendor tracker (columns such as `Vendor`, `Annual cost (USD)`, `Team score`, `Covers` with kinds separated by `;`, and `Legal approved`).

## Which sets count

A set of vendors counts only when all of these hold:

- **Every vendor is approved by legal.** A vendor whose approval is pending or missing can't be bought, however good its score.
- **The total annual cost is at most the budget.** Spending exactly the budget is fine.
- **It has at most the allowed number of vendors.** Each vendor is bought at most once.
- **Together they cover every kind of data needed.** A vendor that covers several kinds counts for each.

## The best set

Search every set that counts, in code: picking by eye or greedily by score per dollar misses the best set.

1. The highest total score wins.
2. Among sets with the same total score, the lower total cost wins.
3. If that still ties, write each set's vendor names in alphabetical order and compare the two lists name by name: the set whose first differing name comes first alphabetically wins.

When no set counts, say so: nothing can be bought within the limits.

## Output format

End your reply with three lines inside `<answer>` and `</answer>`:

```
Vendors: Alpha Feeds, Beta Data
Cost: 8500
Score: 15
```

`Vendors` names the vendors of the best set as the shortlist writes them, in alphabetical order, separated by commas. `Cost` is the set's total annual cost in dollars as a whole number, and `Score` its total score. When no set counts, write `Vendors: none`, `Cost: 0` and `Score: 0`. Nothing else goes inside the block.
