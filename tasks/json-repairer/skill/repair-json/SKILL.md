---
name: repair-json
description: Repairs corrupted JSON text into strict JSON while preserving the original data exactly. Use it when asked to fix a broken JSON document.
---

# Repair json

## Goal

Turn the corrupted JSON text in your message into strict JSON (RFC 8259) that holds exactly the same data the author meant. Repair syntax only; do not alter the data.

## Preserve the data

- Do not add, remove, rename, or reorder keys or array items.
- Do not change any value. A number keeps its numeric content and type, a string keeps its exact characters, a boolean stays a boolean, and null stays null.
- Text inside a string is data, even if it looks like a comment, code literal, or URL with `//`. Leave it unchanged.
- Object key order is not semantically significant, but leave it as written. Whitespace and formatting may be changed.

## Strict JSON requirements

- Use double quotes for keys and strings.
- No comments, trailing commas, single quotes, or unquoted keys.
- Convert Python-style `True`, `False`, and `None` to `true`, `false`, and `null`.
- If `NaN` or `Infinity` appears where the original value was null, write `null`.
- In a single-quoted string, `\'` is an apostrophe; a bare `"` must be escaped as `\"` when converting to double-quoted JSON.
- If the document is cut short at the very end, add only the missing closing braces and brackets.

## Procedure

1. Read the broken JSON text from your message.
2. Find every syntax error. Remove trailing commas after the last member of an object or array, and make any other syntax-only repairs required by the rules above.
3. Use a shell, Python, or your own reasoning to produce and check the repaired text.
4. Make sure the final text parses as strict JSON.

## Output

Return the entire repaired JSON text. Whitespace and formatting do not matter, and object key order does not matter; every key, value, array order, string content, and value type must otherwise match the original exactly.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "repaired_json": "<the repaired text>"
}
```

Its fields:

- `repaired_json` (text): The repaired text
