---
name: build-index
description: Makes a one-line summary per schema tool, sorts them, and detects duplicate names. Use when asked to index a schema set.
---

# Build index

## Goal

Produce one index line per tool in the given schema set: `name: summary`. If two tools have exactly the same name, report the whole set as invalid and list those duplicate names instead of the index.

The agent receives the set's data in the message (usually as the output of a tool-read call). It must compute the index entirely by the rules below, using its own arithmetic or scripting as desired. No external files or plugin tools are available; the data is all in the message.

## Input you will see

- A list of tools, each with:
  - a name (a string)
  - a description (either a string, possibly with newlines/tabs, or `null` / missing)
- The order in which tools appear is irrelevant.

## Steps

1. For each tool, build its summary exactly as described in **Summaries**.
2. Sort the tools by the rules in **Sort order**.
3. Check validity and collect duplicates as described in **Valid vs invalid**.
4. Produce the final result (the answer object is defined elsewhere; your task is to compute the values for `valid`, `duplicates`, and `entries`).

## Summaries

Collapse the original description:

- Replace every run of whitespace (spaces, newlines, tabs, etc.) with a single space.
- Trim leading and trailing spaces.

The summary is the **first sentence** of that collapsed text:

- A sentence ends at the first **period** (`.`) that is immediately followed by a space and an uppercase letter `A`–`Z`.
- A period is the only punctuation that ends a sentence. `?` and `!` do not.
- If no such period exists, the whole collapsed text is the summary.

Apply length limits:

- If the collapsed first sentence is **at most 100 characters**, use it as is.
- If it is longer than 100, cut it to the longest prefix of **whole words** (separated by spaces) that fits in **99 characters**, then append `…` (a single ellipsis character, no space). The total must be at most 100.
  - If the first word alone is longer than 99 characters, cut that word at 99 characters and append `…`.
- If the collapsed description is empty (the original was `null`, an empty string, or only whitespace), use the literal text `(no description)` (including parentheses).

## Sort order

Sort the tools by:

1. Their name **lowercased** (use the normal case-fold for ASCII letters; treat all other characters as is).
2. For names that differ only in case (e.g., `Foo` and `foo`), order them by their **exact** name, with **uppercase letters before lowercase** at the first differing character.

The final index lines are rendered in this order.

## Valid vs invalid

- The set is **valid** if no two tools have **exactly the same name** (including case).
- Names that differ only in case are **not** the same, so they do not make it invalid.

If valid:

- `duplicates` is an empty list `[]`.
- `entries` contains one line per tool, in the sort order above, formatted as `name: summary` (the name exactly as written, a colon, a space, then the summary).

If invalid (two or more tools have exactly the same name):

- `valid` is `false`.
- `duplicates` lists each name that more than one tool has, **once** per such name, in the same sort order (lowercased, then case order).
- `entries` is an empty list `[]`.

## Format of each index line

`<exact tool name>: <summary>`

No extra spaces around the colon except the single space after it. The name is written exactly as it appears in the input.

## Notes

- Only the description text affects the summary. Any other properties (parameters, type, etc.) are ignored.
- No files are written; the answer is computed and returned directly.
- The rules are deterministic; apply them exactly. Use a computer (e.g., Python) if it helps, but the final values must follow the rules precisely.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "valid": <true or false: whether no two tools have exactly the same name>,
  "duplicates": [
    "<string>"
  ],
  "entries": [
    "<string>"
  ]
}
```

Its fields:

- `valid` (true or false): Whether no two tools have exactly the same name
- `duplicates` (list): Each name more than one tool has, once; [] when the set is valid
- `entries` (list): The index
