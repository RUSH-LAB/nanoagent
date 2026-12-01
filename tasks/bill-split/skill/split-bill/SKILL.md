---
name: split-bill
description: Splits a group dinner's bill to the cent, with shared dishes, a coupon, food and alcohol tax, a tip and a treated guest, whenever you are asked to divide one.
---

# Split bill

## Task

Split a group dinner bill so that all amounts are exact to the cent.  
You will be given the people at the table, the line items, a coupon, food and alcohol tax rates, a tip rate, and possibly one treated guest.  
Compute the bill total and each person’s share using exact arithmetic, rounding only at the end.

## Work exactly

Do all intermediate arithmetic with exact rational numbers, not rounded floating-point values.  
You may use a shell or Python, but keep values as fractions or exact cents until the final rounding steps.

## Line costs

For each line item:

- `line cost = price per unit × quantity`
- The line’s cost is split equally only among the people listed as sharing that line.

## Coupon

There is at most one coupon. If there is no coupon, skip this step.

If the coupon is percent:

- It reduces each item it names by that percent of that item’s line cost.
- Items not named get no discount.

If the coupon is an amount off:

- It applies to the named items together.
- Total named cost is the sum of the line costs of all named items.
- Total discount is the coupon amount, but never more than the total named cost.
- Spread the total discount among the named items in proportion to each item’s line cost.
- Items not named get no discount.

After applying the coupon, each line has an after-coupon cost.

## Tax and tip per line

For each line:

- `tax` = after-coupon line cost × the tax rate for that line’s kind (food or alcohol)
- `tip` = line cost before coupon and before tax × the tip rate
- `line total to share` = after-coupon line cost + tax + tip

## Split among people

Start each person’s exact amount at zero. Include every person at the table, even if they shared nothing.

For each line, add:

`line total to share ÷ number of people in that line’s sharing list`

to each person in that line’s sharing list.

## Treated guest

If someone is treated:

- Note their exact amount from the previous step.
- Set their amount to nothing (zero).
- Split the noted amount equally among all other people at the table, including people who shared no items.
- Add that equal share to each other person’s exact amount.

The treated person’s final share is nothing (zero).

## Total

Add together the exact final amounts of everyone at the table after treatment.  
Round this exact total to the nearest cent, with halves rounded up.  
This gives the final total in cents.

## Round each person’s share

For each person:

- Take their exact final amount.
- Cut it down to the cent: drop any fractional part of a cent.
- Keep the leftover remainder for ordering.

Let `total_cents` be the final rounded total in cents.  
Let `sum_cut_cents` be the sum of all people’s cut-down cent amounts.

The missing cents are:

`total_cents − sum_cut_cents`

Sort all people by:

- their leftover remainder, from largest to smallest;
- ties by name alphabetically from A to Z, with the alphabetically first name getting the cent first.

Give one additional cent to the first “missing cents” people in that order.

## Conventions

- All amounts are in dollars and cents.
- Present shares for every person at the table, exactly as written, even if their share is nothing.
- If someone ate nothing, they still appear and still receive their share of any redistributed treated amount.
- Do not round anything until the total and share-cent distribution steps.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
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

- `total` (text): The bill's total, in dollars with two decimals
- `shares` (list): What each person owes, one entry per person at the table
  - `person` (text): A person's name, exactly as the receipt writes it
  - `owes` (text): Dollars with exactly two decimals

List the shares sorted by person name, A to Z.

If the task cannot be done for the case you are given (for example, the bill is missing a price, a rate or who shared an item), write `{"refused": "<why>"}` to `answer.json` instead.
