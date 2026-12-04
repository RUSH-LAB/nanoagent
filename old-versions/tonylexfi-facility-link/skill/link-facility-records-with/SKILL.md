---
name: link-facility-records-with
description: Links facility records to registry entries by exact keys and marks ambiguous or unmatched matches. Use it when asked to reconcile facilities by key.
---

# Link facility records with

## Task

Use the case data provided in the message. Match each incoming facility record to registry records using exact string keys, and produce one output row per incoming record in the same order as the incoming records. Compute the result yourself; you may use any local tools you need. Treat all data as synthetic; do not attempt any live lookup.

## Matching rules

- For each incoming record, first check whether it has a nonempty site key.
- If it does:
  - Compare that site key exactly against the registry records' site keys.
  - Exactly one registry record with that site key: match it. The facility ID is that registry record's ID, and the method is `site_key`.
  - Zero registry records with that site key: no match. The facility ID is `null`, and the method is `unmatched`.
  - More than one registry record with that site key: no match. The facility ID is `null`, and the method is `ambiguous`.
  - Do not fall back to name/address matching when the site key does not yield exactly one match.
- If the site key is empty:
  - Require the name key, address key, and ZIP code all to be nonempty and exactly equal to the corresponding registry strings.
  - If any of those three is missing or empty: no match. The facility ID is `null`, and the method is `unmatched`.
  - If exactly one registry record matches all three: match it. The facility ID is that registry record's ID, and the method is `composite`.
  - If more than one registry record matches all three: no match. The facility ID is `null`, and the method is `ambiguous`.
  - If zero registry records match all three: no match. The facility ID is `null`, and the method is `unmatched`.

## Comparison rules

- Use exact string comparison only.
- Do not trim whitespace, change letter case, fuzzy-match, or convert ZIP codes to numbers.
- The keys are already prepared; compare them exactly as given.

## Output file

- Write a JSON file named `result.json` in your working directory.
- The file must be a single JSON object with exactly one key, `rows`.
- `rows` is an array with one object for each incoming record, in the same order as the incoming records.
- Each row object has exactly these keys:
  - `record_id`: the incoming record's identifier.
  - `facility_id`: the matched registry record's identifier, or `null` when the result is `ambiguous` or `unmatched`.
  - `method`: one of `site_key`, `composite`, `ambiguous`, or `unmatched`, chosen according to the rules above.
- Do not include any extra keys in the outer object or in any row object.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "count": <a whole number: number of answer rows written>
}
```

Its fields:

- `path` (text)
- `count` (whole number): Number of answer rows written
