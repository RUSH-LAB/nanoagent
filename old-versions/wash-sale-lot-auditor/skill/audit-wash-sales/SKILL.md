---
name: audit-wash-sales
description: Finds wash sales in a year of stock trades, works out each sale's realized gain and disallowed loss, and saves the audit. Use it when given a year's trades and asked for wash-sale adjustments.
---

# Audit wash sales

## Input and conventions

- You are given a list of trades. Each trade has: an identifier, a day, a ticker, a side (buy or sell), a whole number of shares, and a price in cents per share.
- No two trades share the same day.
- The shares of each buy are numbered from 1 in that buy's order. Each share starts with a basis equal to that buy's price in cents.
- All amounts are integer cents. No rounding is ever applied.

## Process sales in day order

- Go through the sales one at a time, from the earliest day to the latest. Finish each sale completely before starting the next.
- A sale sells the earliest-bought shares of its ticker that are still held, lowest share number first.

## Identifying loss shares

- A sold share is a loss share exactly when its basis is above the sale's price. Its loss is basis minus price.
- A share sold exactly at its basis has no loss.
- A sale can contain both gain shares and loss shares.

## Finding replacement shares

- For a sale on day D, a replacement share is an unsold share of the same ticker from a buy on day B where the difference between B and D is at most the lookback window given in the case's instructions (the window counts the boundary day; any day outside it does not count).
- Both earlier and later buys qualify.
- Later buys count, and so do the unsold shares of the buy that this sale took shares from.
- Shares sold by any sale do not count as replacements.
- A share that has already absorbed a loss cannot absorb another: each share absorbs at most one loss, ever.
- Tickers never mix: a buy of a different ticker is never a replacement.

## Matching losses to replacements

- Take the sale's loss shares in the order they were sold.
- Each loss share takes the first replacement share left: earliest buy first, lowest share number first.
- If no replacement is left, that loss share stays an allowed loss (it is not disallowed).

## Effects on basis and later sales

- When a loss share is matched to a replacement share, the whole loss is disallowed and added to the replacement share's basis, one share to one share. There is no rounding and no proportional splitting.
- This higher basis affects later sales: a later sale of that replacement share may now be a loss share, and its loss can be matched in turn. Work out each sale's matches in day order, so you know the correct basis for every share at that point.

## Calculating results

- For each sale, compute:
  - Realized gain: the sale's total gain over all its shares, with the disallowed losses left out. If the result is negative, it is a net allowed loss.
  - Disallowed loss: the sum of all losses from that sale that were matched (disallowed). Zero if none.
- List every sale exactly once, regardless of whether it has any disallowed loss, in day order (earliest sale first), both in the saved audit and in `answer.json`.
- Total realized gain is the sum of every sale's realized gain (so disallowed losses are excluded from that sum).

## Output and saved files

- You will save an audit file as a JSON object.
- Its path is formed as `audits/<seed>.json`, where `<seed>` is the case number (a whole number from 1 to 100000).
- The JSON object must have exactly these keys:
  - `seed` – the case number.
  - `sales` – a list, one object per sale, each with `sale_id` (the sale's identifier), `realized_cents` (the realized gain in cents, negative for a loss), and `disallowed_cents` (the disallowed loss in cents, 0 if none).
  - `total_realized_cents` – the total of all realized gains in cents.
- The saved audit file must exist and contain exactly these values, with no other keys.
- `answer.json` holds the same keys and values as the saved audit, plus `path`.

- You may use any tools you like (a shell, Python) to perform the calculations. There is no restriction on how you compute, as long as the result is exactly right.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "seed": <a whole number: the case number, 1 to 100000>,
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "sales": [
    {
      "sale_id": "<the sale's trade id>",
      "realized_cents": <a whole number: the gain after disallowance, in cents; negative for a loss>,
      "disallowed_cents": <a whole number: the loss disallowed as a wash sale, in cents; 0 if none>
    }
  ],
  "total_realized_cents": <a whole number: the sum of every sale's realized_cents>
}
```

Its fields:

- `seed` (whole number): The case number, 1 to 100000
- `path` (text): The saved audit, relative to your working directory (`audits/<seed>.json`)
- `sales` (list): One line per sale
  - `sale_id` (text): The sale's trade id
  - `realized_cents` (whole number): The gain after disallowance, in cents; negative for a loss
  - `disallowed_cents` (whole number): The loss disallowed as a wash sale, in cents; 0 if none
- `total_realized_cents` (whole number): The sum of every sale's realized_cents
