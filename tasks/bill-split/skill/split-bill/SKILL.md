---
name: split-bill
description: Split a group dinner's bill to the cent, with shared dishes, a coupon, food and alcohol tax, a tip and a treated guest. Use it when asked to split a group dinner's bill to the cent, with shared dishes, a coupon, food and alcohol tax, a tip and a treated guest.
---

# Split bill

You are splitting a group dinner bill to the cent. The message contains the full case data: the people at the table, the receipt lines, tax rates, tip percent, any coupon, and who is treated. Do not assume you have any special receipt-reading tools or separate receipt files; compute from the supplied data yourself. You may use a shell, Python, or other available tools.

Work in exact arithmetic. Do not round anything until the final total round.

## Rules

1. A line costs `price × qty`. That line is shared equally only among the people listed in its `shared_by`.

2. At most one coupon applies.
   - A percent coupon takes its stated percentage off each item/line it names.
   - An amount coupon takes its stated dollar amount off the items/lines it names together, but never more than those items/lines cost together. Spread that discount over those items/lines in proportion to their cost before the coupon.

3. Each line is taxed at its kind’s tax rate on its cost after the coupon.

4. The tip for each line is the tip percentage of that line’s cost before the coupon and before tax.

5. For each line, the amount to be paid is:
   `after-coupon cost + tax + tip`
   and each person in that line’s `shared_by` owes an equal share of it.

6. Add each person’s shares from every line to get their exact amount.

7. If a person is treated:
   - they owe zero,
   - their exact amount from step 6 is split equally among everyone else at the table,
   - include people who ate nothing in that equal split.

## Final rounding and shares

- The total is the exact sum of every person’s final exact amount, rounded half up to the cent once.
- To make shares that add up to that total:
  - cut each person’s exact final amount down to the cent,
  - distribute the still-missing cents one at a time to the people with the largest cut-off remainders,
  - if two or more people tie on a cut-off remainder, give the extra cent to the name that comes first in A to Z order.
- Use names exactly as written on the receipt.
- Include every person at the table, including treated people and people who ate nothing, even if they owe zero.
- Amounts are in dollars with exactly two decimal places.
- The final shares must add up exactly to the total.
- Order of the shares does not matter.

## Your answer

Write `answer.json` in the current directory: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "receipt": "<a bundled receipt file's name>",
  "total": "<the bill's total, in dollars with two decimals>",
  "shares": [
    {
      "person": "<a person's name, exactly as the receipt writes it>",
      "owes": "<dollars with exactly two decimals>"
    }
  ]
}
```

Its fields:

- `receipt` (text): A bundled receipt file's name
- `total` (text): The bill's total, in dollars with two decimals
- `shares` (list): What each person owes, one entry per person at the table
  - `person` (text): A person's name, exactly as the receipt writes it
  - `owes` (text): Dollars with exactly two decimals

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
