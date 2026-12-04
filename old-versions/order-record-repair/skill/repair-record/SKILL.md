---
name: repair-record
description: 'Repairs a messy order record into a strict schema: order id, email, quantity, unit price, country, ship date, express. Use it when asked to clean up an order record.'
---

# Repair record

## Job

Repair a messy order record into seven normalized fields. You are given the record text in the message; you may use a shell or Python to help. Work from the raw text exactly as supplied.

## Parsing the record

Try to parse the record text as loose JSON: single quotes, bare keys, and trailing commas are tolerated. If that fails, try reading it as `name: value` lines. If neither works, every field is unfixable.

For each field, start from exactly the raw text it has. If the record has no such field, or its text cannot be read, use an empty string. Trim surrounding whitespace from the raw value before applying the normalization rules.

## Normalization rules

Apply these rules to each trimmed raw value. Never guess, correct, or invent a value. If a value cannot be normalized by the rule, that field is unfixable.

### Order id

- Accept, case-insensitively, an optional `ORD` prefix, with spaces, `#`, `_`, or `-` allowed before the digits, followed by exactly five digits.
- Output `ORD-` plus those five digits.
- Anything else: unfixable.

### Email

- Trim, lowercase, and drop a leading `mailto:`.
- It must then be a normal `user@domain.tld` address.
- Anything else: unfixable.

### Quantity

- Accept only a whole number written as digits, optionally followed by `.0` or `.00`; strip those decimals.
- The resulting integer must be between 1 and 99.
- Anything else: unfixable.

### Unit price

- Accept an optional `$` or `USD ` prefix.
- Thousands separators are allowed only in proper groups of three.
- At most two decimal places are allowed.
- Convert to whole US cents; `0` is a valid price of 0 cents.
- A missing value, or anything else, is unfixable.

### Country

- Recognized codes and names, case-insensitively:
  - `US`: `us`, `usa`, `united states`, `united states of america`
  - `CA`: `ca`, `can`, `canada`
  - `MX`: `mx`, `mex`, `mexico`, `méxico`
  - `GB`: `gb`, `uk`, `united kingdom`, `great britain`
  - `DE`: `de`, `germany`, `deutschland`
  - `FR`: `fr`, `france`
  - `JP`: `jp`, `japan`
  - `TW`: `tw`, `taiwan`
- Output the two-letter code.
- Anything else: unfixable.

### Ship date

- Accept `YYYY-MM-DD`, `MM/DD/YYYY` (month/day order), or `Month D, YYYY` with a full or three-letter month name.
- Must be a real calendar date.
- Output `YYYY-MM-DD`.
- Anything else: unfixable.

### Express

- Accept `true`/`false`, `yes`/`no`, `y`/`n`, `t`/`f`, `1`/`0`, case-insensitively.
- Output `true` or `false`.
- Anything else, including an empty value, is unfixable.

## Unfixable fields

A field that is missing or cannot be normalized is unfixable. In the repaired result, use:

- empty string for the order id, email, country, and ship date;
- `0` for quantity and unit price;
- `false` for express.

Do not invent or adjust any value yourself.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "order_id": "<the order id, ORD- and five digits, e.g. ORD-10002; empty when unfixable>",
  "email": "<the customer's email, lower case; empty when unfixable>",
  "quantity": <a whole number: how many were ordered, 1 to 99; 0 when unfixable>,
  "unit_price_cents": <a whole number: the price of one, in whole US cents, e.g. 1999 for $19.99; 0 when unfixable>,
  "country": "<the ISO 3166 two-letter country code, e.g. US; empty when unfixable>",
  "ship_date": "<the ship date, YYYY-MM-DD; empty when unfixable>",
  "express": <true or false: whether it ships express; false when unfixable>,
  "unfixable": [
    "<one of order_id, email, quantity, unit_price, country, ship_date, express>"
  ]
}
```

Its fields:

- `order_id` (text): The order id, ORD- and five digits, e.g. ORD-10002; empty when unfixable
- `email` (text): The customer's email, lower case; empty when unfixable
- `quantity` (whole number): How many were ordered, 1 to 99; 0 when unfixable
- `unit_price_cents` (whole number): The price of one, in whole US cents, e.g. 1999 for $19.99; 0 when unfixable
- `country` (text): The ISO 3166 two-letter country code, e.g. US; empty when unfixable
- `ship_date` (text): The ship date, YYYY-MM-DD; empty when unfixable
- `express` (true or false): Whether it ships express; false when unfixable
- `unfixable` (list): Every field that is missing or cannot be normalized, named order_id, email, quantity, unit_price, country, ship_date or express

List `unfixable` sorted from smallest to largest (numbers by value, text A to Z in plain character order).

If the task cannot be done for the case you are given (for example, no record is given), write `{"refused": "<why>"}` to `answer.json` instead.
