---
name: receipt-top-item
description: Find the item a shopper spent the most on from a photo of a store receipt, by comparing the printed line totals.
---

# The biggest item on a receipt

## Reading the receipt

Each item line reads: the item's name (one to three words), the quantity, `x`, the unit price, and the line total at the right. The lines after the items (SUBTOTAL, TAX, TOTAL) are not items.

## The biggest item

What a shopper spent the most on is the item with the highest **line total** (quantity × unit price, as printed at the right), not the highest unit price and not the largest quantity. The totals are printed: read and compare them; nothing needs computing. Read the name in full, as printed.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own:

```
<answer>
Item: <the item's name as printed>
Line total: <its line total, with two decimals>
</answer>
```
