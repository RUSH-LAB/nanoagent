---
name: audit-extraction
description: Audit the facts an extraction model pulled from document pages, checking each one's quoted evidence line against the exact source page, and save each fact's outcome as audit.csv.
---

# Auditing extracted facts against their source pages

An extraction model read document pages and pulled out facts. Each fact claims a document, a page, a field, a value, and the evidence: the exact line of the page it read them from. Before anyone relies on the facts, check every one against the page itself. Do it with a program, never by eye: every character counts.

## The files

- `pages/<document>/page-<n>.txt`: the source pages, document by document (`pages/lease-118/page-3.txt` is page 3 of `lease-118`).
- `extracted.jsonl`: one fact per line: `id`, `document`, `page` (a number), `field`, `value` and `evidence` (the quoted line; empty when the model gave none).

## Reading a page

Split the page's text into lines as Python's `str.splitlines` does. Take each line exactly as it is: no trimming, no change of case or Unicode form, no partial matches.

A line is a **field line** when the text before its first `=` is a valid key: a lowercase ASCII letter followed by up to 63 lowercase letters, digits or underscores. Its key is that text, and its value is everything after the first `=`, which may be empty and may contain more `=` signs. Any other line (a heading, a sentence, a line with spaces or capitals before the `=`) is prose.

## Each fact's outcome

Apply the first rule that fits:

1. `missing_document`: there is no such document.
2. `missing_page`: the document exists but has no such page.
3. `missing_quote`: the evidence is empty.
4. `quote_mismatch`: the evidence is not exactly one of the lines of that page (a line on another page does not count).
5. `malformed_quote`: the evidence line is not a field line.
6. `key_mismatch`: its key is not the fact's field.
7. `value_mismatch`: its value is not exactly the fact's value.
8. `source_conflict`: the page's field lines give the fact's field more than one distinct value (a repeated identical line is no conflict).
9. `supported`: none of the above.

## Output format

Save `audit.csv` in the working folder: a header line `fact_id,outcome`, then one line per fact, in the order of `extracted.jsonl`: its `id`, a comma, and its outcome as named above.
