---
name: receipt-top-item
description: Find the item a shopper spent the most on from a photo of a store receipt, from the amounts printed at the right of each item line and any discounts printed under them.
---

# The biggest item on a receipt

## Reading the receipt

Each item line has the item's name, as the till prints it, and an amount at the right. Some items print a second line under the name that says how the amount was reached: a quantity at a unit price (`4 @ 1.99`) or a weight at a price per pound (`1.85 lb @ 2.49 /lb`). That line has no amount of its own; the item's amount is the one at the right of the item line.

A discount (a coupon, store-card savings or instant savings) prints on its own line directly under the item it belongs to, with its amount followed by a minus sign or preceded by one (`2.00-`, `-2.00`). It always belongs to the item just above it.

The lines from SUBTOTAL down (tax, total, the payment and any summary of savings) are not items. A `T` after an amount only marks the item as taxed; tax is never part of an item's cost.

## The biggest item

What a shopper spent the most on is the item with the highest **cost**: its amount at the right, less any discount printed under it. Not the highest unit price, the largest quantity or the amount before a discount. Read the printed amounts; the only arithmetic is taking a discount off its item.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own:

```
<answer>
Item: <the item's name exactly as printed>
Cost: <its cost, with two decimals>
</answer>
```
