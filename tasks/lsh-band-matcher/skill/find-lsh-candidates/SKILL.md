---
name: find-lsh-candidates
description: Find which documents are LSH banding candidates for a query document from MinHash signatures, for a given number of bands and rows per band.
---

# Find LSH candidates

## The signatures

The near-duplicate pipeline writes its MinHash signatures as JSON lines, one per document: `{"doc_id": ..., "minhash": [...]}`. The query is the document the person names; every other line is an indexed document.

## The bands

With `b` bands of `r` rows, every signature must have exactly `b × r` values. Band `j` (counting from 0) is the run of `r` consecutive values starting at position `j × r`: band 0 is values 0 to r−1, band 1 is values r to 2r−1, and so on. Bands are consecutive runs, never every b-th value.

A band's bucket is its band number together with its values: the pipeline hashes the text `<j>|<v1>,<v2>,...` with SHA-256 and keeps the first 16 hex digits. So two signatures share a bucket in band `j` exactly when their values in band `j` are identical, and the same values in two different bands never collide.

## Candidates

A document is a candidate when it shares the query's bucket in at least one band. How similar the signatures look overall does not matter: one shared band makes a candidate, and many equal values spread over different bands make none.

List the candidates with the most shared bands first; documents with the same number are ordered by `doc_id`, alphabetically.

## A bad signature

If any signature (the query's or a document's) does not have exactly `b × r` values, nothing is matched: report the first one, checking the query first and then the documents in the file's order.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own. One line per candidate, in the order above: `<doc_id>: bands <j>, <j>, ...`, with its shared bands in increasing order. When no document is a candidate, the only line is `Candidates: none`. When a signature has the wrong length, the only line is `Error: <doc_id>`. For example:

```
<answer>
report-v2: bands 0, 3, 7
report-v1: bands 3
</answer>
```
