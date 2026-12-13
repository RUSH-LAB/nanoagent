---
name: count-daily-users
description: Work out how many distinct users were active on each UTC day of a reporting period from one or more event exports.
---

# Count daily active users

The reporting team wants people, not events. Use the date range in the request, including both endpoints. Count a user once on each UTC day they appear. If several exports are attached, they cover the same account system: combine their events before counting. Don't add the separate files' counts together.

The exports are UTF-8 CSV files with a `timestamp,user_id` header. Read them as CSV: a quoted comma is part of the field and a doubled quote inside a quoted field stands for one quote. Ignore records that don't have exactly two fields. Strip surrounding whitespace from the user ID and skip it if it is then empty. Treat the rest as an opaque string: keep capital letters, leading zeros, punctuation and internal spaces as supplied.

A timestamp must be a valid calendar date and time written `YYYY-MM-DDTHH:MM:SS`, optionally followed by fractional seconds, then `Z` or a signed `HH:MM` offset (hours 00–23, minutes 00–59). Skip invalid timestamps and ones without a timezone; don't infer an offset from other rows. Convert to UTC **before** choosing the day or applying the date range. An event recorded locally outside the requested dates can still belong to the report.

## Output format

End your reply with `<answer>` and `</answer>` on separate lines. Between them give one line per requested day, oldest first, in the form `YYYY-MM-DD: count`. Write the count as a nonnegative decimal integer without leading zeros. Include days with zero users. Don't include a heading, total, or any dates outside the requested range in the block.
