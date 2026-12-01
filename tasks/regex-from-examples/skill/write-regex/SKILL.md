---
name: write-regex
description: Writes a regex that exactly matches a described standard format under restricted syntax rules. Use it when asked for a regex pattern for a named format.
---

# Write regex

## Goal

Write the regex for the format described in the case. It must match every string that format allows and reject every string it does not allow. Follow the description exactly, not just the examples.

## Whole-string matching

The regex must match the entire input string, as Python's `re.fullmatch` does. Do not use `^` or `$`; make the pattern consume the whole string.

## Regex dialect

Use only:

- literal characters, escaping `. $ ( ) [ ] { } * + ? | \` when you mean them literally
- `.` for any character except a newline
- `\d`, `\D`, `\w`, `\W`, `\s`, `\S`
- character classes such as `[0-9a-f]` or `[^,]`
- groups `(...)` and non-capturing groups `(?:...)`
- alternation `|`
- quantifiers `*`, `+`, `?`, `{n}`, `{n,}`, `{n,m}`, with counts within the stated limit

Do not use anchors, lookarounds, backreferences, named groups, inline flags, or lazy quantifiers. `\d` is ASCII digits only; `\w` is ASCII letters, digits, and underscore. Keep the regex within the maximum length stated in the case.

## Building the pattern

From the description, determine:

- the exact characters allowed and whether letter case matters
- any number ranges, including the smallest and largest allowed values
- whether leading zeros are allowed, required, or forbidden
- the required number of digits or characters
- which components are optional and how they combine
- any separators or delimiters
- edge cases near the boundaries of each range

Build the pattern to include every allowed string. Check that it rejects empty strings and any extra or missing characters that are not allowed.

## Testing

Use a shell, Python, or your own tools to test the regex with full-string matching semantics. Test the allowed examples, rejected examples, and the boundary cases named in the description. If anything fails, adjust the pattern and re-test until it matches exactly the described format.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "format": "<one of time24, hex_color, semver, us_zip, octet, identifier, slug, price>",
  "pattern": "<a regex in the allowed dialect above, at most 80 characters>"
}
```

Its fields:

- `format` (one of `time24`, `hex_color`, `semver`, `us_zip`, `octet`, `identifier`, `slug`, `price`): The text format the regex must describe
- `pattern` (text): A regex in the allowed dialect above, at most 80 characters
