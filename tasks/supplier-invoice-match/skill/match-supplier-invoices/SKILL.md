---
name: match-supplier-invoices
description: Review pending supplier invoice lines against purchase orders, posted warehouse receipts and returns, and earlier AP approvals to decide which charges to hold.
---

# Review invoices before payment

Use the purchase order, warehouse and AP exports attached to the request. They cover the same close. Each pending invoice line claims one purchase order line, and the pending batch has at most one claim per purchase order line. Review each line separately.

- Match on the purchase order number and line number. If there is no matching PO line, hold it for `unknown_po_line`. If the PO line belongs to a different supplier, hold it for `supplier_mismatch`. Either of these stops the review for that line. Leave its quantity and price diagnostics blank.
- Add the units on posted receipts and subtract the units on posted returns for that PO line. Ignore pending warehouse movements. Cap the net received quantity at the quantity ordered. Subtract the units on earlier approved AP lines for that PO line and floor the result at zero. Void AP lines do not count.
- Hold for `invalid_quantity` if the claimed units are zero or negative. Hold for `quantity_over_available` if the claim exceeds the remaining billable units. Hold for `price_mismatch` if the billed unit price differs from the agreed unit price. Prices in the exports are whole cents. If several reasons apply, include all of them. A matched line with no reason is approved.

## Output format

Save `invoice_review.csv` in the working folder. Use exactly this header:

```csv
invoice_id,invoice_line,decision,reason_codes,available_qty,authorized_unit_cents
```

Include each pending invoice line once, in the input's order, copying its invoice ID and line number. Use `approve` or `hold` for the decision. List reason codes in alphabetical order, joined with `|`. Leave the reason field blank on approvals. For a matched PO line, write the remaining billable quantity and agreed unit price as whole numbers, even if the invoice is on hold. If there are no pending lines, return the header alone.
