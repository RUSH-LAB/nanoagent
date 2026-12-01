---
name: audit-evidence
description: Audits source pages against claimed facts by parsing lines and applying precedence rules to classify each fact and count support. Use when given facts and page text.
---

# Audit evidence

## Parsing Source Text

- Split each page's text into lines using Python's `str.splitlines`.
- A line is field evidence only when it is exactly:
  - a lowercase ASCII letter followed by up to 63 lowercase letters, digits, or underscores,
  - then an equals sign,
  - then any exact value (the value may be empty, and may itself contain equals signs).
- The key a line binds is the text before its first equals sign; its value is everything after that first equals sign.
- No trimming, Unicode normalization, substring matching, or prose inference. Every space and Unicode character inside a line is significant; the line is taken literally.

## Classifying Each Fact

For each fact, you know the document it claims, the page within that document, the quoted line it claims as evidence, and the key and value it claims that line binds.

Apply the first applicable rule in this exact order:

1. If the claimed document is not provided, the outcome is `missing_document`.
2. Else, if the claimed page does not exist for that document, the outcome is `missing_page`.
3. Else, if the quoted line is empty (zero characters), the outcome is `missing_quote`.
4. Else, if the quoted line is not exactly one of the lines obtained from that source page, the outcome is `quote_mismatch`.
5. Else, if the quoted line does not have the exact `key=value` form described above (it has no equals sign, or the text before its first equals sign is not a valid key), the outcome is `malformed_quote`.
6. Else, if the key bound by that line is not exactly the same as the fact's claimed key, the outcome is `key_mismatch`.
7. Else, if the value after the equals sign is not exactly the same as the fact's claimed value, the outcome is `value_mismatch`.
8. Else, if on that same source page there is more than one distinct value for the same key (i.e., two or more different values appear in grammar-valid lines for that key), the outcome is `source_conflict`. Repeated identical lines (same key and same value) do not count.
9. Otherwise, the outcome is `supported`.

## Distinct Values for Each Fact

- For each fact, list the distinct exact values for its claimed key on its claimed source page, but only from lines that are grammar-valid (i.e., lines matching `key=value` with that exact key).
- If the claimed document or page is absent, or if no such lines exist, the list is empty.
- Remove duplicate values; only distinct values are included, in the order they first appear on the page.

## Counting

- Each fact produces exactly one outcome.
- A fact is supported only when its outcome is `supported`.
- A fact is rejected when its outcome is any of the other failure outcomes.
- Report the number of supported facts and the number of rejected facts.

## Implementation

- Do all parsing, rule application, and counting in a program (e.g., Python). Do not infer or decide by eye.
- The input data is provided in the message; nothing else is needed.
- Produce the complete typed result as specified, without any modification.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "findings": [
    {
      "fact_id": "<the audited fact>",
      "status": "<one of supported, missing_document, missing_page, missing_quote, quote_mismatch, malformed_quote, key_mismatch, value_mismatch, source_conflict>",
      "observed_values": [
        "<string>"
      ]
    }
  ],
  "supported_count": <a whole number: number of supported facts>,
  "rejected_count": <a whole number: number of facts with a failing provenance check>
}
```

Its fields:

- `findings` (list): Exactly one complete finding for every input fact
  - `fact_id` (text): The audited fact
  - `status` (one of `supported`, `missing_document`, `missing_page`, `missing_quote`, `quote_mismatch`, `malformed_quote`, `key_mismatch`, `value_mismatch`, `source_conflict`): First applicable failure under the documented priority, or supported
  - `observed_values` (list): Distinct exact values for this fact key on the source page
- `supported_count` (whole number): Number of supported facts
- `rejected_count` (whole number): Number of facts with a failing provenance check

List `findings` sorted by `fact_id`, A to Z (plain character order, as Python's sorted() gives).
