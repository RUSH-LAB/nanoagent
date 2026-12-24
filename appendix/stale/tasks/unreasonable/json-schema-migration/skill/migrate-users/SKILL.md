---
name: migrate-users
description: Migrate legacy user records (a CSV, JSON or JSON Lines export) to the v2 user schema with cleaned, typed fields, saved as users_v2.json.
---

# Migrating legacy users to v2

A legacy export holds user records with the fields `id`, `full_name`, `email`, `active`, `zip` and `country`. It comes as a CSV with a header row, a JSON array of objects, or JSON Lines (one object per line). Every value in it is a string as typed into the old system, except that JSON may give the id, or a US ZIP code, as a number. Some systems export users in another shape: see "Other shapes of export" below. Turn every record into one v2 record: keep every record and every id, add none, and keep the export's order.

## Field by field

- `user_id`: the legacy `id`, as a whole number. Keep every digit: some ids are too long for a floating-point number.
- `display_name`: `full_name` with leading and trailing whitespace removed and every inner run of whitespace (spaces, tabs) collapsed to one space. Keep accents and letter case.
- `email`: `email` trimmed and lower-cased.
- `enabled`: `true` when `active`, trimmed and ignoring case, is `yes`, `true` or `1`; `false` for anything else, including values like `y` or `enabled`.
- `postal_code`: `zip` trimmed and otherwise kept exactly as written, as text: leading zeros, inner spaces and dashes stay, and nothing is added to one that looks short. Only a `zip` that JSON gives as a number has lost its leading zeros: work out `country_code` first, and when that is `US`, write the number as five digits, so `501` becomes `00501`.
- `country_code`: `country` trimmed and upper-cased; when that leaves it blank, `US`.

## Other shapes of export

In these, first find each user's `id`, `full_name`, `email`, `active`, `zip` and `country` as described here, then clean them up field by field as above. Each user counts as one legacy record.

**Records of two versions in one file.** Every record has a `version`, the number 1 or 2. This is the old software's own numbering, not the v2 schema you are writing. Version 1 is the plain record described at the top. Version 2 has `id` and `active` beside the name, which is split into `first_name` and `last_name` (join them with a space), and keeps `email`, `zip` and `country` inside `contact`. Some version 2 records still carry version 1's `full_name`, `email`, `zip` or `country` next to the new fields. Those are out of date: ignore them, even where the value in `contact` is blank.

**Accounts, profiles and addresses in three files.** An account has an `id` and `active`. A profile has an `account_id`, `full_name` and `email`. An address has an `account_id`, `zip`, `country` and `primary`, which is `true` or `false`. Each account is one user, in the order of the accounts file.

- Two ids are the same when their numbers are, as text or as a number and whatever their leading zeros: `"0042"` and `42` are one account.
- Take the `zip` and the `country` from one and the same address: the account's primary address, or, when none of its addresses is primary, the first of them in the addresses file.
- An account may have no profile or no address, and a profile or an address may lack a value or give it as `null`. A name, email, zip or country missing this way is blank.
- Leave out profiles and addresses that belong to no account in the accounts file.

**An export and a file of later edits.** Each line of the edits file is one edit: the `id` of a user in the export and the fields that changed, named as in the export. Make the edits in the file's order, each on top of the ones before it, and clean up the fields only after the last one. A field the edit doesn't mention keeps the value it had. A field the edit sets to `null` is cleared: it is blank unless a later edit fills it again, and a blank `active` is `false`. Edits never change an id or the order of the users.

**Members listed under their employers.** Each employer has a `zip`, a `country` and a list of `members`, and each member is one user, employer by employer, in the order of each list. A member whose `zip` is missing, `null`, empty or only whitespace gets the employer's `zip`, and the same goes for `country`, each on its own. Where the employer has none either, the value is blank. The employers themselves are not users, and one without members adds no record.

## Output format

Save `users_v2.json` in the working folder: a JSON array with one object per legacy record, in the export's order, each object with exactly the keys `user_id` (a number), `display_name` (a string), `email` (a string), `enabled` (`true` or `false`), `postal_code` (a string) and `country_code` (a string). An export with no records gives `[]`.
