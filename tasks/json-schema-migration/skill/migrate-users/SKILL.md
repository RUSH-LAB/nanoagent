---
name: migrate-users
description: Normalizes legacy user records and writes the migration JSON report. Use when asked to convert them.
---

# Migrate users

## Input
Your message gives a batch's name and its legacy user records, each with an id, a full name, an email, an active flag, a zip code and a country. You may use a shell or Python to compute and check values.

## Normalization rules
Produce one normalized record for every legacy record, keeping every user id; never add, drop or duplicate a user.

- `user_id`: the legacy id, unchanged, as a whole number.
- `display_name`: the full name with surrounding whitespace stripped and every internal run of whitespace collapsed to a single space.
- `email`: the email with surrounding whitespace stripped, all lower case.
- `enabled`: the active flag with surrounding whitespace stripped, ignoring case: `true` for `yes`, `true` or `1`, and `false` for `no`, `false` or `0` (a JSON boolean).
- `postal_code`: the zip code with surrounding whitespace stripped, kept as text, leading zeros and all; never a number.
- `country_code`: the country with surrounding whitespace stripped, upper case; `US` if that leaves it blank.

## Report file
The report is a JSON object with exactly two keys:
- `batch`: the batch's name.
- `records`: one object per legacy record, sorted by `user_id`, smallest first. Each has exactly the keys `country_code`, `display_name`, `email`, `enabled`, `postal_code` and `user_id`.

Write its bytes in this one canonical form, so the digest is fixed:
- keys sorted alphabetically at every level;
- no spaces outside text values: items separated by `,` and keys from values by `:`;
- non-ASCII characters written as themselves (UTF-8), not escaped;
- one newline character at the end, and nothing else.

This is what Python's `json.dumps(report, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"`, encoded as UTF-8, produces.

Take the SHA-256 of exactly those bytes, as 64 lower-case hexadecimal characters: that is the digest. Save the bytes at `reports/result-<digest>.json` (in a `reports` folder in your working directory (the folder you were started in)).

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "batch": "<the batch's name>",
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "digest": "<the SHA-256 of the saved report file, 64 lower-case hexadecimal characters>",
  "count": <a whole number: the number of records in the report>
}
```

Its fields:

- `batch` (text): The batch's name
- `path` (text): The saved report's path, `reports/result-<digest>.json`
- `digest` (text): The SHA-256 of the saved report file, 64 lower-case hexadecimal characters
- `count` (whole number): The number of records in the report
