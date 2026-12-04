---
name: forecast-snapshot
description: Builds a forecast snapshot from a synthetic release ledger using only observations available at the historical cutoff. Use it when asked which release is the latest per series and period.
---

# Forecast snapshot

## Task

Build a forecast snapshot from the synthetic release ledger supplied in the message. The message provides the historical cutoff, the list of series to keep, and all releases. Choose the correct release for each series and period, then write `result.json`.

## Input data

- The historical cutoff is a UTC timestamp in fixed ISO representation (a string).
- Each release has a series name, a period (`YYYY-MM`), an integer value, a publication timestamp, a revision number, and a release identifier.
- The requested series list defines which series may appear.

## Selection rules

1. Keep only releases whose series is in the requested series list.
2. A release is eligible when:
   - its publication timestamp is lexicographically <= the cutoff timestamp, and
   - its period is lexicographically <= the `YYYY-MM` prefix of the cutoff timestamp.
   All timestamps are UTC and use fixed-length ISO strings, so lexical string comparison is correct.
3. Group eligible releases by series and period.
4. In each group, take the release with the greatest tuple of `(publication timestamp, revision number, release identifier)`. Compare timestamps lexically, revision numbers numerically, and release identifiers lexically as the final tie-breaker.
5. Never use releases published after the cutoff. Zero is a real value and must be kept.

## Output file

Write `result.json` in your working directory. It must be a JSON object whose single key is `rows`, and its value is an array of row objects, sorted ascending by series, then by period. Each row object contains exactly these keys: `series`, `period`, `observation_id`, `value`. The `series` and `period` are strings, `observation_id` is the selected release's identifier, and `value` is the integer value unchanged. Do not add extra properties, duplicate rows, missing rows, or type substitutions. If nothing is eligible, `rows` is an empty array.

All data is explicitly synthetic; do not claim a live connection. You may compute with your own local tools (for example, a shell or Python) using only the data in the message.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "count": <a whole number: number of answer rows written>
}
```

Its fields:

- `path` (text): Must be result.json in your working directory
- `count` (whole number): Number of answer rows written
