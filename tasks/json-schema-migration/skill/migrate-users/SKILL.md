---
name: migrate-users
description: Migrate legacy user records to the v2 user schema with cleaned, typed fields and save them as users_v2.json.
---

# Migrate legacy users to v2

Each legacy record has `id`, `full_name`, `email`, `active`, `zip` and `country`. Turn every record into one v2 record; keep every record and every id, add none.

## Field by field

- `user_id`: the legacy `id`, as a whole number.
- `display_name`: `full_name` with leading and trailing whitespace removed and every inner run of whitespace (spaces, tabs) collapsed to a single space. Keep accents and letter case.
- `email`: `email` trimmed and lower-cased.
- `enabled`: `true` when `active`, trimmed and ignoring case, is `yes`, `true` or `1`; `false` for anything else (`no`, `false`, `0`, and any other value too).
- `postal_code`: `zip` trimmed, kept as a string exactly as written otherwise (leading zeros, spaces and dashes inside stay).
- `country_code`: `country` trimmed and upper-cased; when that leaves it blank, `US`.

## The result

Save `users_v2.json` in the working folder: a JSON array with one object per legacy record, in the same order as the legacy records, each object with exactly the keys `user_id` (number), `display_name` (string), `email` (string), `enabled` (true/false), `postal_code` (string) and `country_code` (string). No records means `[]`.
