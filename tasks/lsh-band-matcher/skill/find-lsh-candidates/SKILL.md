---
name: find-lsh-candidates
description: Finds LSH band-collision candidates between a query signature and document signatures. Use when asked to match a query to documents by MinHash band buckets.
---

# Find lsh candidates

## Task

You are given the MinHash signature for a query and for each document, plus the band layout: the number of bands and the number of rows per band. Determine which documents are LSH candidates with the query, and for each candidate which bands collide.

Use a shell, Python, or other local tools if helpful. No rounding is involved; all results are exact.

## Signatures and bands

- Each signature is a sequence of integer values.
- Every signature must have exactly `bands * rows` entries.
- Number the bands from 0 upward.
- Band `j` is the slice of `rows` consecutive entries starting at index `j * rows` and ending just before index `(j + 1) * rows`.

## Bucket IDs

- For each band, build the string:
  `<j>|<v1>,<v2>,...`
  where `j` is the band number and `v1,v2,...` are that band's entries in order, with no spaces.
- Encode that string as UTF-8 and compute its SHA-256 digest.
- The bucket ID is the first 16 hex characters of the digest, lowercase.

## Candidate rule

- A document is a candidate if its bucket ID equals the query's bucket ID in at least one band.
- Compare band by band; the band numbers must match.
- Use the bucket IDs exactly as computed. Do not add, remove, reorder, or alter buckets or candidate pairs.

## Ordering and ties

- Report every document's bucket IDs in the original input order of the documents.
- Within each document's bucket list, and for the query, put band 0 first, then band 1, and so on.
- For each candidate, list the shared bands in increasing band order.
- Sort candidate pairs by the number of shared bands, most first.
- Break ties by document identifier, lexicographically ascending.

## Declining

If any signature's length is not exactly `bands * rows`, or the band layout is otherwise inconsistent, do not compute anything: write `{"refused": "<why>"}` to `answer.json` instead.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "query_buckets": [
    "<string>"
  ],
  "documents": [
    {
      "doc_id": "<the document's id>",
      "buckets": [
        "<string>"
      ]
    }
  ],
  "pairs": [
    {
      "doc_id": "<a document that shares a bucket with the query in at least one band>",
      "bands": [
        <a whole number: integer>
      ]
    }
  ]
}
```

Its fields:

- `query_buckets` (list): The query's bucket ID in each band, band 0 first
- `documents` (list): Every document's bucket IDs, in the input order
  - `doc_id` (text): The document's id
  - `buckets` (list): The document's bucket ID in each band, band 0 first
- `pairs` (list): Candidate pairs (query, doc_id), most shared bands first, ties by doc_id
  - `doc_id` (text): A document that shares a bucket with the query in at least one band
  - `bands` (list): The bands, in increasing order, in which the document and the query share a bucket
