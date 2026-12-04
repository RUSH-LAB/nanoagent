---
name: price-day
description: Prices a thrift store's inventory for one store day using age markdowns and the weekly colour discount. Use it whenever asked what each item costs.
---

# Price day

## Goal
Work out, for one store day, what every item in a thrift store's inventory costs, or whether it has been pulled from the floor. The case data is in the inventory file the message names; use a shell or Python for arithmetic as you like. Price every item exactly once.

## Data given in the case
- The query day.
- The markdown rules: age bands and their percentage off, the pull age, the colour-of-the-week percentage, and the minimum price.
- The weekly colour rotation.
- For each item: its id exactly as written, its tag colour, its original price, and the store day it was tagged.

## Age markdown
- An item's age is the query day minus the day it was tagged, in days.
- Use the age bands supplied: each band has a maximum age and a percent off; an item takes the percent of the first band, in the order given, whose maximum age is at least its age.
- At or above the pull age supplied, the item is PULLED and has no price.

## Colour of the week
- Count weeks from opening: week = (query day - 1) // 7, so days 1 through 7 are week 0.
- The colour of the week is rotation[week % len(rotation)].
- Work this colour out once from the query day. Every item whose tag colour matches it gets the colour-of-the-week percentage off.

## Choosing the discount and status
- Discounts never stack. Use the larger of the age discount and the colour-of-the-week discount, never their sum.
- If both discounts are zero, the status is FULL_PRICE.
- Otherwise, if the colour discount is larger than or equal to the age discount, the status is COLOR_OF_THE_WEEK.
- If the age discount alone is larger, the status is MARKED_DOWN.
- A PULLED item stays PULLED no matter what colour it wears.

## Price
- Price = original price × (1 - discount), rounded half up to the cent.
- If the calculated price is below the minimum price, report the minimum price.
- Exception: if the original price is already below the minimum price, report that original price.
- Write every price as a decimal string with exactly two places. PULLED items have null price.

## Files to create
- Use the fixed run token 0123456789abcdef (16 lowercase hex digits).
- Create files under reports/<run token>/:
  - run.json: a JSON object with the single key "run" and the run token as its value.
  - task.json: a JSON object with keys "run" and "inventory". "run" is the run token; "inventory" is the inventory path from the task input.
  - prices.json: a JSON object with keys "lines" and "task".
    - "lines" is an object with exactly twelve keys: t01, t02, t03, t04, t05, t06, t07, t08, t09, t10, t11, t12. Use t01 for the first item in the inventory data, t02 for the second, and so on. Each value is an object with keys "status" and "price", using the status and price you determined for that item.
    - "task" is an object with the key "inventory" set to the inventory path from the task input.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "task": {
    "inventory": "<the inventory file, relative to your working directory, e.g. inventory.json>"
  },
  "run": "<the fixed run token>",
  "lines": [
    {
      "item": "<the item's id, exactly as the inventory file writes it>",
      "status": "<one of FULL_PRICE, MARKED_DOWN, COLOR_OF_THE_WEEK, PULLED>",
      "price": <text or null: the price on the query day, as a decimal string with exactly two places; null when the item is PULLED>
    }
  ]
}
```

Its fields:

- `task` (object): The task input, exactly as given
  - `inventory` (text): The inventory file, relative to your working directory, e.g. inventory.json
- `run` (text)
- `lines` (list): One line per item, in the inventory file's order
  - `item` (text): The item's id, exactly as the inventory file writes it
  - `status` (one of `FULL_PRICE`, `MARKED_DOWN`, `COLOR_OF_THE_WEEK`, `PULLED`): FULL_PRICE, MARKED_DOWN, COLOR_OF_THE_WEEK or PULLED
  - `price` (text or null): The price on the query day, as a decimal string with exactly two places; null when the item is PULLED

List `lines` sorted by `item`, A to Z (plain character order, as Python's sorted() gives).
