---
name: balance-batches
description: Split weighted items (jobs, test suites, chapters, tasks with durations) into a fixed number of non-empty groups so the heaviest group is as light as possible, exactly.
---

# Balancing items into batches

You get items, each with a name and a whole-number weight (minutes, usually), and the number of batches to fill. Split them so that:

- every item goes into exactly one batch, whole (items are never cut or shared);
- there are exactly that many batches, and none is empty;
- the **heaviest batch** (the largest sum of weights in one batch) is as small as possible.

Only the heaviest batch matters: any split that reaches the least possible heaviest load is right, whatever the other batches weigh, and the items need not stay in their listed order.

## Getting it exactly right

Quick rules are not enough: putting the largest items first onto the lightest batch, or filling batches in listed order, often ends a few minutes above the best split, and the average load (total ÷ batches) is only a lower bound that a split may not reach. With at most a dozen items, try every way of assigning items to batches (a short script, pruning any branch already above the best found) and keep the split with the smallest heaviest batch.

If there are **fewer items than batches**, no split leaves every batch non-empty: say so.

## Output format

Explain the split briefly, then end the reply with an `<answer>` block: one line per batch, `Batch: <item>, <item>, ...` with the item names exactly as given, in any order, then `Heaviest: <load>`, the heaviest batch's total as a bare number. When no split exists, the block holds the single line `No split`.

```
<answer>
Batch: render-a, render-d
Batch: render-b, render-c
Heaviest: 42
</answer>
```
