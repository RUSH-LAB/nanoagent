---
name: build-archive-manifest
description: Build the checksum manifest of a project folder's archive from its archive-rules file, listing each file's path, size and SHA-256.
---

# Build an archive manifest

When someone sends a project folder somewhere (a release, a data deposit, a backup, a submission), we send a manifest with it so the receiver can check every file arrived intact. The manifest lists exactly the files the project's archive rules pick.

## The archive rules

Every project keeps its rules in a file named `archive-rules` at the top of its folder. Each line is `include <pattern>` or `exclude <pattern>`; blank lines and lines starting with `#` are ignored.

A pattern is matched against a file's whole path relative to the project folder, written with `/` between folders (`src/app/main.py`), never against the file name alone or a part of the path:

- `*` matches any run of characters, empty included, within one folder or file name: it never matches `/`.
- `?` matches exactly one character other than `/`.
- `**` matches any run of characters across folders, `/` included. When it is followed by `/`, as in `**/` (`**/*.csv`, `docs/**/index.md`), that part may also match no folder at all, so `**/*.csv` matches `summary.csv` at the top as well as `data/a/b.csv`.
- Every other character matches only itself, case included.
- Names that start with a dot are ordinary names: `*` and `**` match them like any other.

Which files go in:

1. Candidates are every regular file anywhere under the project folder, hidden files and files in hidden folders included. Folders themselves are never listed.
2. If the rules have no `include` line, every candidate is picked; otherwise a candidate is picked when at least one `include` pattern matches it.
3. A picked file that matches any `exclude` pattern is dropped. An exclude always wins, wherever it stands in the file: the order of the lines never matters, and a later `include` never brings back an excluded file.

The `archive-rules` file is a candidate like any other: it goes in only if the rules pick it.

## Output format

For each file that goes in, record its path (as above, relative to the project folder), its size in bytes, and the SHA-256 of its exact bytes as 64 lowercase hex digits. Read files as bytes: never let line endings or text decoding change what you measure.

Save the manifest as `manifest.csv` in your working directory, beside the project folder (not inside it), as a CSV with the header `path,size,sha256` and one row per file, sorted by path in plain character order, comparing the whole path string character by character by code point (so `Z` comes before `a`, and `data-raw/x` before `data/x` because `-` comes before `/`). With no file picked, the manifest is the header alone. Leave the project folder unchanged.

Then tell the person how many files are in the manifest.
