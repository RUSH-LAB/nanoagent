---
name: migrate-users
description: Migrate legacy user records (a CSV, JSON or JSON Lines export) to the v2 user schema with cleaned, typed fields, saved as users_v2.json.
---

# Migrating legacy users to v2

A legacy export holds user records with the fields `id`, `full_name`, `email`, `active`, `zip` and `country`. It comes as a CSV with a header row, a JSON array of objects, or JSON Lines (one object per line). Every value in it is a string as typed into the old system, except that JSON may give the id as a number. Turn every record into one v2 record: keep every record and every id, add none, and keep the export's order.

## Field by field

- `user_id`: the legacy `id`, as a whole number.
- `display_name`: `full_name` with leading and trailing whitespace removed and every inner run of whitespace (spaces, tabs) collapsed to one space. Keep accents and letter case.
- `email`: `email` trimmed and lower-cased.
- `enabled`: `true` when `active`, trimmed and ignoring case, is `yes`, `true` or `1`; `false` for anything else, including values like `y` or `enabled`.
- `postal_code`: `zip` trimmed and otherwise kept exactly as written, as text: leading zeros, inner spaces and dashes stay.
- `country_code`: `country` trimmed and upper-cased; when that leaves it blank, `US`.

## Output format

Save `users_v2.json` in the working folder: a JSON array with one object per legacy record, in the export's order, each object with exactly the keys `user_id` (a number), `display_name` (a string), `email` (a string), `enabled` (`true` or `false`), `postal_code` (a string) and `country_code` (a string). An export with no records gives `[]`.
