---
name: find-etfs
description: Lists up to 20 ETFs that hold a stock, ranked by that stock's weight in each fund. Use it when asked which ETFs own a named stock.
---

# Find etfs

## Job

Given a query that names a stock by ticker or company name, list up to 20 ETFs that hold that stock, ranked by how large that stock is within each ETF. Use only the lookup outputs supplied in the message; they come from a frozen snapshot and are authoritative.

## Supplied data

The message contains:

- A stock search result for the query.
- If a stock matched, a holdings result for that stock, including a date string and an ETF list.

You may use your own tools to process the supplied data, but the data values must come only from the message.

## Rules

- Copy the query exactly as given: same spelling, capitalization, and punctuation.
- The stock search result lists matching stocks in best-match order. Use only the first candidate, regardless of what other candidates appear.
- Copy the first candidate's ticker and name exactly as returned.
- If the stock search result has no candidates, stop: `found` is false, `stock` is null, the date string is empty and the ETF list is empty. Do not use any other source.
- Otherwise `found` is true and `stock` holds the first candidate's ticker and name.
- If there is a candidate, use the holdings result supplied for that candidate.
- The holdings result contains up to 20 ETFs.
- Keep the holdings date string exactly as returned.
- Keep the ETF list exactly as returned: same entries, same order, each ETF ticker, each ETF name, and each percentage copied character for character.
- The percentage is the stock's share of that ETF's net assets in percent, already formatted as text with four decimal places. Do not convert it, round it, reformat it, re-sort the list, or drop or add entries.
- The supplied ETF list is already ranked by the stock's share of each ETF's net assets in percent, descending, with ties broken alphabetically by ETF ticker. Preserve that order exactly.
- Do not re-run lookups, try alternate spellings, or combine outputs from different cases.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "query": "<the task's query, exactly as given>",
  "found": <true or false: boolean>,
  "stock": {
    "ticker": "<string>",
    "name": "<the company's name as SEC lists it, e.g. NVIDIA CORP>"
  },
  "as_of": "<string>",
  "etfs": [
    {
      "ticker": "<the ETF's ticker, e.g. SMH>",
      "name": "<the ETF's full name, e.g. VanEck Semiconductor ETF>",
      "weight_pct": "<the stock's share of the ETF's net assets in percent, exactly 4 decimals, as text, e.g. \"7.5170\" (N-PORT's percentage, summed over the ETF's lots of the stock, rounded half up)>"
    }
  ]
}
```

Its fields:

- `query` (text): The task's query, exactly as given
- `found` (true or false)
- `stock` (object or null)
  - `ticker` (text)
  - `name` (text): The company's name as SEC lists it, e.g. NVIDIA CORP
- `as_of` (text)
- `etfs` (list)
  - `ticker` (text): The ETF's ticker, e.g. SMH
  - `name` (text): The ETF's full name, e.g. VanEck Semiconductor ETF
  - `weight_pct` (text): The stock's share of the ETF's net assets in percent, exactly 4 decimals, as text, e.g. "7.5170" (N-PORT's percentage, summed over the ETF's lots of the stock, rounded half up)
