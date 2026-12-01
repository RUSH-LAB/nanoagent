---
name: build-archive-manifest
description: Applies include/exclude glob patterns to a fixture directory and reports each selected file's path, byte size, and SHA-256. Use when asked to filter files by path patterns.
---

# Build archive manifest

## Goal

Determine which regular files in the fixture directory are selected after applying the include and exclude glob patterns. Use the metadata supplied in the request message; do not rely on any files or tools that are not available to you.

## Input

The request message gives you the fixture directory, the include patterns, the exclude patterns, and metadata for every available regular file. For each regular file, the metadata supplies its fixture-relative path using `/` separators, its raw byte size, and its lowercase hexadecimal SHA-256 digest. These supplied values are authoritative; use them exactly as given.

## Path and glob rules

- Paths are relative to the fixture directory and use `/` separators.
- Patterns match complete fixture-relative paths, not just file names or partial paths.
- `*` matches zero or more characters except `/`.
- `?` matches exactly one character except `/`.
- `**` matches across directory boundaries.
- A `**/` prefix may also match zero directories.

## Selection rules

- If there are no include patterns, every available regular file is initially selected.
- If there is at least one include pattern, a file is selected when at least one include pattern matches it.
- After include selection, remove any selected file that matches at least one exclude pattern.
- Exclude patterns always win over include patterns.

## Result requirements

- Include each remaining file exactly once.
- Use the path, byte size, and SHA-256 digest exactly as supplied.
- Do not follow symlinks; only the regular files described in the supplied metadata count.
- Do not invent files; only the supplied regular files are candidates.
- Sort the remaining files by fixture-relative path in ascending lexical order.

## Working with the data

You may use a shell, Python, or any other available tool to parse the data, apply the patterns, or verify your reasoning. The supplied metadata is the source of truth for file sizes and digests.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "entries": [
    {
      "path": "<normalized fixture-relative file path using '/' separators>",
      "size": <a whole number: file size in bytes>,
      "sha256": "<lowercase hexadecimal SHA-256 digest of the file bytes>"
    }
  ]
}
```

Its fields:

- `entries` (list): Selected files in ascending lexical path order
  - `path` (text): Normalized fixture-relative file path using '/' separators
  - `size` (whole number): File size in bytes
  - `sha256` (text): Lowercase hexadecimal SHA-256 digest of the file bytes
