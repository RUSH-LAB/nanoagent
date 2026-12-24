---
name: build-tool-index
description: Build a compact one-line-per-tool index from a tool list (names and descriptions), with exact summary, truncation and sort rules, or report the names that repeat.
---

# Building a compact tool index

The tool list is a JSON array of tools, each with a `name` and usually a `description` (missing, `null`, empty or only whitespace counts as no description); other fields such as `inputSchema` don't matter. The order of the list doesn't matter either.

## Repeated names

If two tools have exactly the same name (same case), there is no index: report each such name once. Names that differ only in case (`Send_note`, `send_note`) are different names.

## Each tool's summary

1. Collapse the description: every run of whitespace (spaces, tabs, newlines) becomes one space, and the ends are trimmed.
2. Keep its first sentence: up to and including the first period that is directly followed by a space and a capital letter A to Z. Only a period ends a sentence (not `?` or `!`), and a period followed by a lowercase letter (`e.g. the`) does not. With no such period, the whole collapsed text is the sentence.
3. If that sentence is 100 characters or fewer, it is the summary. If it is longer, keep the most whole words (split at spaces) that fit in 99 characters and add `…` (one ellipsis character, no space before it); if the first word alone is longer than 99 characters, keep its first 99 characters and add `…`.
4. A tool with no description gets `(no description)`.

## Order

Sort the tools by name lowercased. Names equal once lowercased (`Export_notes`, `export_notes`) go by exact name, with the capital letter first where they first differ.

## Output format

End your reply with `<answer>` on a line of its own, then one line per tool in that order, `<name>: <summary>`, then `</answer>` on a line of its own:

```
<answer>
add_days: Adds days to a date.
clear_cache: (no description)
</answer>
```

If names repeat, the block instead holds one line per repeated name, in the same order, `Duplicate: <name>`.
