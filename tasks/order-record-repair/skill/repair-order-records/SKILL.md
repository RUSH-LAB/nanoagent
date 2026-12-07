---
name: repair-order-records
description: Repair saved order records (loose JSON or name-value text) into the shop's import format, field by field by fixed rules, leaving blank every field no rule can repair.
---

# Repair order records for import

Each saved order is one text file. The import format has seven fields: `order_id`, `email`, `quantity`, `unit_price` (written as whole cents), `country`, `ship_date` and `express`. Repair each field by the rules below. Never guess, correct or invent a value: a field that is missing, or whose value no rule repairs, is left blank so someone can look it up.

## Reading a record

- If the text starts with `{`, read it as JSON, loosened: a comma before the closing `}` is dropped, single quotes are taken as double quotes (only when the record has no double quotes at all), and bare keys are quoted. A value that is not a string is taken as its JSON text (`2` is `2`, `12.0` is `12.0`, `true` is `true`); `null` is empty.
- Otherwise, if every non-blank line is `name: value`, read those lines.
- Anything else (XML, free text, a CSV row) is not readable: every field is blank, even when a value can be seen in it.
- Only the seven names above count, spelled exactly. A field the record does not have is blank. Trim the whitespace around each value before the rules below; an empty value is blank.

## The rules

- **order_id**: case aside, an optional `ORD`, then any spaces, `#`, `_` or `-`, then exactly five digits. Written `ORD-` and the five digits. Four or six digits are not repaired.
- **email**: lower-cased, with a leading `mailto:` dropped. It must then be a plain address: letters, digits and `._%+-` before one `@`, then a domain of letters, digits and hyphens in dot-separated parts ending in a dot and at least two letters. `name(at)example.com` or `name@example` is not repaired.
- **quantity**: digits only, optionally followed by a dot and zeros (`3.00` is 3), between 1 and 99. `0`, `100` and `2.5` are not repaired.
- **unit_price**: an optional `$` or `USD` (any case, a space allowed after it), then a non-negative amount with at most two decimals. Commas are allowed only as thousands separators in groups of three (`1,250.5`); `3,99` is not a price. Written as whole cents: `$1,250.5` is `125050`, `0` is `0`. A negative amount or three decimals is not repaired.
- **country**: case aside and with dots removed, one of: `us`, `usa`, `united states`, `united states of america` (US); `ca`, `can`, `canada` (CA); `mx`, `mex`, `mexico`, `méxico` (MX); `gb`, `uk`, `united kingdom`, `great britain` (GB); `de`, `germany`, `deutschland` (DE); `fr`, `france` (FR); `jp`, `japan` (JP); `tw`, `taiwan` (TW). Written as the two-letter code. Any other name, `England` included, is not repaired.
- **ship_date**: `YYYY-MM-DD`; `M/D/YYYY`, always month first (`03/04/2027` is March 4); or a month name, full or three letters (`Dec`, `December`), then the day and the year (`Dec 1, 2026`). It must be a real calendar date (no February 29 outside a leap year, no month 13). Written `YYYY-MM-DD`.
- **express**: `true`, `yes`, `y`, `t` or `1` is true; `false`, `no`, `n`, `f` or `0` is false, case aside. Written `true` or `false`. Anything else, or empty, is not repaired.

## Output format

End your reply with `<answer>`, then the import file's lines, then `</answer>`, each on a line of its own. The first line is the header `file,order_id,email,quantity,unit_price_cents,country,ship_date,express`. Then one line per order file, in order of file name: the file's name and the seven repaired values, separated by commas, each blank when it cannot be repaired:

```
<answer>
file,order_id,email,quantity,unit_price_cents,country,ship_date,express
order-a.txt,ORD-20417,sam@example.org,4,2599,DE,2027-05-02,false
order-b.txt,ORD-20418,,1,,US,,true
</answer>
```
