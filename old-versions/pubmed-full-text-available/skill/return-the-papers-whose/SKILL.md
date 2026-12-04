---
name: return-the-papers-whose
description: Finds which papers in a list have free full text on PubMed and returns them in order. Use it when asked to identify papers PubMed offers free.
---

# Return the papers whose

## Goal
Return, from the supplied list of papers, only the papers whose full text PubMed offers for free.

## How to decide availability
The message gives each paper as an identifier type and an identifier value. The identifier type is one of PMID, DOI, or article title. Resolve each paper to a PubMed record:

- PMID: use the PubMed record with that PMID.
- DOI: use the PubMed record that has exactly that DOI.
- Article title: use the single PubMed record that the title identifies.

If an identifier does not resolve to a PubMed record, mark the paper unavailable. If a title does not identify exactly one PubMed record, mark it unavailable.

A paper is available only when its resolved PubMed record is in PubMed's `free full text[sb]` subset. Do not use other open-access indicators or publisher pages.

The message gives the papers and the result of each PubMed lookup (which record an identifier resolves to, and whether that record is in the free full text subset). Work from those results; do not query PubMed again. You may use a shell or Python.

When a paper is available, report it with the identifier type and value it had in the input, not with its PMID.

## Order and duplicates
Preserve the input order. If the same paper appears more than once in the input, include it only at its first occurrence. Two input papers are the same when they have the same identifier type and the same value: a PMID compared exactly, a DOI compared case-insensitively, and a title compared case-insensitively after collapsing runs of whitespace to one space and dropping one trailing period. Keep the first occurrence's exact type and value. Unavailable papers are omitted.

## Output files
Write `answer.json` in the current working directory. Write `availability.json` in the same directory, next to `answer.json`.

`availability.json` has this shape:

- It is an object with one key, `papers`.
- `papers` is a list with one entry per input paper, in input order, including duplicate entries.
- Each entry is an object with exactly these keys:
  - `kind`: `"pmid"`, `"doi"`, or `"title"`, matching the input paper's identifier type.
  - `value`: the identifier value exactly as given.
  - `pmid`: the resolved PubMed ID as a string, or `null` if the paper did not resolve.
  - `available`: `true` if the paper resolved to a PubMed record in the `free full text[sb]` subset, otherwise `false`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "available": [
    {
      "kind": "<one of pmid, doi, title>",
      "value": "<the PMID, DOI, or article title>"
    }
  ]
}
```

Its fields:

- `available` (list): Input papers whose PubMed record is in the free full text subset, in input order, duplicates removed
  - `kind` (one of `pmid`, `doi`, `title`): Whether value is a PMID, a DOI, or an article title
  - `value` (text): The PMID, DOI, or article title
