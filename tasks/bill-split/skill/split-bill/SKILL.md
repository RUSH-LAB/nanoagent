---
name: split-bill
description: Split a group dinner's bill to the cent, with shared dishes, a coupon, food and alcohol tax, a tip and a treated guest. Use it when asked to complete the split-bill task.
---

# Split bill

## The job

Split a group dinner's bill to the cent, with shared dishes, a coupon, food and alcohol tax, a tip and a treated guest.

## Background and rules

Split the dinner bill for the bundled receipt dinner-4.json. Its data is: people Kai, Lena, Mo, Noor; lines: Curry 16.00 x 1, food, shared by Kai; Birthday cake 8.00 x 1, food, shared by Kai, Lena and Mo; Beer 6.00 x 2, alcohol, shared by Mo; Noodles 14.00 x 1, food, shared by Lena. Food tax is 7.5 percent, alcohol tax is 10 percent, tip is 15 percent. There is one coupon: an amount coupon of 6.00 dollars off Curry and Noodles together, capped at what they cost together and spread over those items in proportion to their cost. Lena is treated. Work in exact arithmetic and round only at the end. A line's cost is price times qty, split equally only among its shared_by. Tax is per line on its cost after the coupon. Tip is per line on its cost before the coupon and before tax, at 15 percent. Each person owes their share of every line they share: after-coupon cost plus tax plus tip, divided among the line's shared_by. Lena is treated: she owes 0.00, and the exact amount she would have owed is split equally among everyone else at the table, including Noor, who ate nothing. The total is the exact sum of everyone's amounts, rounded half up to the cent once. To get shares, cut each person's exact amount down to the cent; distribute the cents still missing from the total one each to the people with the largest cut-off remainders, ties going to the name first in A to Z order. Submit a share for all four people with names exactly as written; order does not matter, and amounts are dollars with two decimals such as 25.23 or 0.00.

## The input

- receipt: dinner-4.json

## Your answer

Work it out however you like. Keep any scratch files in the current directory or in the folder $TMPDIR names.

When you are done, write `answer.json` in the current directory: one JSON object shaped like this example.

```json
{
  "receipt": "dinner-4.json",
  "total": "23.41",
  "shares": [
    {
      "person": "...",
      "owes": "23.41"
    }
  ]
}
```

Its fields:

- `receipt` (text): A bundled receipt file's name, such as 'dinner-1.json'
- `total` (text): The bill's total, in dollars with two decimals, such as '23.41'
- `shares` (list): What each person owes, one entry per person at the table
  - `person` (text): A person's name, exactly as the receipt writes it
  - `owes` (text): Dollars with exactly two decimals: digits, a point and two digits, such as '23.41' or '0.00'

If the task cannot be done for this input (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
