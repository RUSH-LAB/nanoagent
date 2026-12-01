---
name: normalize-records
description: Normalizes messy startup funding and YC batch text into US dollars, funding round, season, year, and totals. Use it when asked to standardize startup records.
---

# Normalize records

## Job
Normalize each startup record's funding text and batch text. Process every record in the order given. For each record, decide whether its funding text discloses an amount; if so, convert that amount to whole US dollars. Identify the funding round, the batch season, and the batch year. Keep the input order and compute totals for all records.

## Funding text
- Each funding text has at most one amount and one currency, with nothing else that expresses an amount or currency.
- Currencies are the US dollar, euro, British pound and Chinese yuan (¥ and RMB both mean the yuan), written as a symbol or code, on either side of the number.
- Numbers may contain commas. A multiplier may be present: thousand, million, billion, or the Chinese units for ten thousand and hundred million, with their usual abbreviations. Multiply the written number by the multiplier to get the amount. Without a multiplier, the amount is the number exactly as written.
- The funding text may name a round: pre-seed, seed, or Series A through D. Map these to pre-seed, seed, series-a, series-b, series-c, series-d. If no round is named, the stage is unknown.
- A text that explicitly says no amount is disclosed, or that is empty, discloses no amount. Such a text may still name a round. Any other funding text discloses an amount.

## Conversion to US dollars
- Use these fixed rates: 1 USD = 1 USD; 1 EUR = 1.08 USD; 1 GBP = 1.27 USD; 1 CNY = 0.14 USD. For the ¥ symbol, use the CNY rate.
- Multiply the disclosed amount by its currency's rate.
- Round the product to the nearest whole US dollar, with halves away from zero.
- Do not round or convert at any earlier step.

## Batch text
- The batch text names a season and a year.
- Map winter, spring, summer, or fall, or their one-letter codes, to Winter, Spring, Summer, Fall: W is Winter, X is Spring, S is Summer and F is Fall. Case does not matter.
- A two-digit year means 2000 plus that number. Valid batch years are 2005 through 2030.

## Totals and ordering
- Keep records in the order given.
- Use each startup's name exactly as given.
- For a record that discloses an amount, use the rounded US-dollar amount. For a record that discloses no amount, use null for that amount.
- Add all disclosed US-dollar amounts. If no record discloses an amount, the total is 0.
- Count the records that disclosed no amount.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "records": [
    {
      "company": "<the company's name, exactly as given>",
      "disclosed": <true or false: whether the funding text states an amount>,
      "funding_usd": <a whole number or null: integer>,
      "stage": "<one of pre-seed, seed, series-a, series-b, series-c, series-d, unknown>",
      "season": "<one of Winter, Spring, Summer, Fall>",
      "year": <a whole number: the batch's four-digit year>
    }
  ],
  "total_usd": <a whole number: the sum of every disclosed funding_usd>,
  "undisclosed": <a whole number: how many records do not disclose an amount>
}
```

Its fields:

- `records` (list): One record per input record, in the input's order
  - `company` (text): The company's name, exactly as given
  - `disclosed` (true or false): Whether the funding text states an amount
  - `funding_usd` (whole number or null)
  - `stage` (one of `pre-seed`, `seed`, `series-a`, `series-b`, `series-c`, `series-d`, `unknown`): The funding round; unknown when the text names none
  - `season` (one of `Winter`, `Spring`, `Summer`, `Fall`): The batch's season
  - `year` (whole number): The batch's four-digit year
- `total_usd` (whole number): The sum of every disclosed funding_usd
- `undisclosed` (whole number): How many records do not disclose an amount
