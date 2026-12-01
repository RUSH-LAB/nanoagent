---
name: audit-bloom-memory
description: 'Audits a Bloom filter''s already-tried memory for a seed: classifies each candidate key as a false positive or false negative. Use it when asked to check such a filter.'
---

# Audit bloom memory

## Job

For one seed, a Bloom filter is used as an already-tried memory. You are auditing it against an exact log. The prompt gives you a candidate list and, for each candidate key, two facts:

- whether the Bloom filter says the key was already tried;
- whether the exact log says the key was already tried.

Check every candidate key. You may use a shell, Python, or any local tool to compare the facts; all needed data is in the prompt.

## Rules

1. A **false positive** is a candidate where the filter says "tried" but the exact log says "not tried".
2. A **false negative** is a candidate where the filter says "not tried" but the exact log says "tried".
3. A sound Bloom filter can have false positives but never false negatives. Therefore, a false negative means the filter is corrupted.
4. If there is at least one false negative, the corruption flag is true. Otherwise it is false. False positives alone do not mean corruption.
5. When the two facts agree, the candidate is neither a false positive nor a false negative.

## Reporting

- Report every false positive and every false negative.
- Use each candidate key exactly as it appears in the candidate list.
- List each key at most once.
- A missed candidate fails the audit.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "false_positives": [
    "<string>"
  ],
  "false_negatives": [
    "<string>"
  ],
  "corrupted": <true or false: true when there is any false negative>
}
```

Its fields:

- `false_positives` (list): Every candidate the filter says was tried but the exact log never tried
- `false_negatives` (list): Every candidate the exact log tried but the filter says was not
- `corrupted` (true or false): True when there is any false negative

List `false_positives` and `false_negatives` each sorted A to Z in plain character order. A list with no keys is `[]`.
