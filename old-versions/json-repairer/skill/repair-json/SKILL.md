---
name: repair-json
description: Repair a broken or non-standard JSON document into strict JSON holding exactly the same data, and save it as repaired.json.
---

# Repair JSON

Fix the syntax only; the data must come out exactly as the author meant it.

## Keep the data

- Never add, remove, rename or reorder keys or array items, and never change a value.
- Every value keeps its content and type: `1` stays `1`, `1.0` stays `1.0`, `6.02e+23` stays that number, and the string `"true"` (or `"True"`, `"None"`, `'false'`) stays a string.
- Text inside a string is data, even when it looks like a comment (`//`, `/* */`), a literal or a URL with `//`.

## Fix the syntax

- Keys and strings in double quotes; quote bare (unquoted) keys.
- Single-quoted strings or keys become double-quoted. Inside a single-quoted string, `\'` is an apostrophe and a bare `"` must be escaped as `\"`; a doubled backslash `\\` stays one escaped backslash.
- Remove `//` line comments and `/* */` block comments that sit outside strings.
- Remove trailing commas after the last member of an object or array; add a comma where one is missing between two members.
- Python's bare `True`, `False` and `None` become `true`, `false` and `null`.
- `NaN` and `Infinity` (bare) stand where the value was null: write `null`.
- A document cut short at the very end needs only its missing closing brackets and braces, in the right order.

## The result

Save the repaired document as `repaired.json` in the working folder: strict JSON (RFC 8259), UTF-8, no key twice in one object. Indentation and spacing are free.
