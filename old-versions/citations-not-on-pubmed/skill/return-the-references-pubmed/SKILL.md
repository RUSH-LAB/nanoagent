---
name: return-the-references-pubmed
description: Resolves which references PubMed cannot match to a single record. Use it when asked for unresolved citations from a set of references.
---

# Return the references pubmed

## Task

Given the references in the case, determine which ones PubMed cannot resolve to a single record. The message gives the result of each lookup (a PubMed search for a DOI, a citation match for a citation). Work from those results; do not query NCBI again. You may use a shell or Python.

## Resolution statuses

Use these exact statuses:

- `resolved`: the lookup found exactly one record.
- `not_found`: the lookup found no record; for a citation this includes an unknown journal.
- `ambiguous`: the lookup found more than one record.

A reference is unresolved when its status is `not_found` or `ambiguous`.

## Duplicate detection

Two references are the same when they have the same kind and the same normalized value.

- For a DOI: case-fold the value.
- For a citation: split on `|`, strip surrounding whitespace from each of the five fields, and collapse internal runs of whitespace to one space. Compare all five normalized fields; compare the journal, volume, page and author case-insensitively.

When removing duplicates, keep the first occurrence's exact kind and value.

## resolution.json

Create `resolution.json` in your working directory root. It must contain exactly one JSON object with one key, `"references"`. The value is a list with one entry per input reference, in input order. Each entry has exactly these keys:

- `"kind"`: `"doi"` or `"citation"`.
- `"value"`: the input reference exactly as supplied.
- `"status"`: `"resolved"`, `"not_found"`, or `"ambiguous"`.
- `"pmid"`: the PMID string when the status is `"resolved"`, otherwise `null`.

## Output

From the rows in `resolution.json`, take the entries whose status is `not_found` or `ambiguous`. Keep them in input order, remove duplicates by the duplicate rule above, and report only those references.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "unresolved": [
    {
      "kind": "<one of doi, citation>",
      "value": "<the DOI, or a citation as journal|year|volume|first_page|author>"
    }
  ]
}
```

Its fields:

- `unresolved` (list): Input references PubMed cannot match to one record, in input order, duplicates removed
  - `kind` (one of `doi`, `citation`): Whether value is a DOI or a bibliographic citation
  - `value` (text): The DOI, or a citation as journal|year|volume|first_page|author
