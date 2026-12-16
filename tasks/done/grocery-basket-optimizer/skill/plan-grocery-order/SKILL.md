---
name: plan-grocery-order
description: Find the cheapest grocery order that covers a shopping list from a shop's search results, respecting required labels and per-order limits.
---

# Plan the cheapest grocery order

The person says what they need (an amount of each item, sometimes with labels such as organic or gluten free) and gives the search results they copied from their grocery shop's app. Find the cheapest order that covers everything, or say that it cannot be done.

## Reading the search results

The results come under one heading per search, `Results for "<search>"`. Each product is a block: its name and package size (`Orchard Gala Apples, 1 kg`), its price (the first amount on that line; a unit price may follow it), any label lines (several labels on one line are separated by ` · `), and `Limit N per order`.

- A product counts only towards the item it was found under: the search for that item.
- A product counts towards an item that needs labels only if it carries every one of those labels. Go by the label lines, never by the product's name or what you know about it. Products without the labels do not count, however cheap.
- Packages are whole: buy 0 up to the product's limit of each, never part of one.
- Sizes: 1 kg = 1000 g, 1 L = 1000 ml, `ct` counts pieces.

## The cheapest order

An order covers an item when the packages bought for it add up to at least the amount needed. Buying more than needed is fine and is often cheaper, so do not stop at the smallest amount that covers it, and do not trust the unit prices: compare the totals of every possible combination. The order must cover every item. If some item cannot be covered within the limits, the whole order is not possible.

If several orders share the lowest total, any of them is right.

## Output format

End your reply with `<answer>`, the lines below, then `</answer>`, each on a line of its own.

If the order is possible: one line per product bought, `<quantity> x <name and size exactly as listed>` (for example `3 x Orchard Gala Apples, 1 kg`), in any order, each product once, then `Total: ` and the order's total price with the shop's currency symbol and two decimals (`Total: $8.40`).

If it is not possible, the single line `Not possible`.
