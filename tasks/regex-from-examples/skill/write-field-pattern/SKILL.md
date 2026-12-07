---
name: write-field-pattern
description: Write the validation pattern for a form or schema field from a description of its format, in the validator's safe regex dialect, allowing exactly the values the format allows.
---

# Write a field validation pattern

Our schema validator checks a field's value against a pattern with a small, safe regex engine. The pattern must allow **exactly** the values the format describes: every value it allows and none it does not, not only the examples someone mentions.

## How the validator matches

- The pattern always has to match the **whole value**, as Python's `re.fullmatch` does. Anchors are not needed and not allowed.
- `\d` is ASCII 0-9 only and `\w` is ASCII letters, digits and underscore, as with Python's `re.ASCII`.

## The dialect

Allowed:

- literal characters (any character); a special character `. $ ( ) [ ] { } * + ? | \` written literally is escaped with a backslash (`\.`, `\$`), and any other non-alphanumeric character may be escaped too;
- `.` for any character but a newline;
- `\d \D \w \W \s \S` and `\n \t \r \f \v`;
- character classes `[...]` with ranges and `^` negation (`[0-9a-f]`, `[^,]`);
- groups `(...)` and `(?:...)`, alternation `|`;
- quantifiers `* + ?` and `{n}`, `{n,}`, `{n,m}` with counts up to 20.

Refused: anchors (`^ $ \b \A \Z`), lookarounds, backreferences, named groups, inline flags, lazy or possessive quantifiers, other escapes, and patterns over 80 characters.

## Getting it exactly right

Work out from the description, before writing anything:

- which characters are allowed, and whether case matters;
- exact lengths, and which parts are optional;
- number ranges, with both ends, and how values near them are written (`23` allowed, `24` not);
- leading zeros: allowed, required or forbidden (`0` alone is often fine where `00` and `07` are not);
- separators and how many of them.

Then test the pattern with full-string matching on values at every boundary, on each side, and on values with a character too many, too few or out of place, until it allows exactly the format.

## Output format

Explain briefly what the pattern does, then end your reply with `<answer>` on a line of its own, then `Pattern: ` followed by the pattern exactly as the validator takes it (no quotes, no slashes around it), then `</answer>` on a line of its own:

```
<answer>
Pattern: [A-Z]{2}-\d{4}
</answer>
```
