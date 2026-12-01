---
name: tonylexfi-drift-plan
description: Creates a safe field-by-field schema migration plan from a baseline and batch profile. Use it when asked to classify each field's action and reason.
---

# Tonylexfi drift plan

## Input

You are given the case data in the message: a baseline schema and an observed batch profile. The baseline lists each declared field with a scalar type (`integer`, `number`, `string`, or `boolean`) and whether nulls are allowed. The observed profile lists, for each field, the distinct non-null types observed (an empty list means the field was all null in the batch) and the number of nulls observed. A field absent from the observed list is absent from the entire batch. Treat all data as synthetic; do not claim a live connection. You may use local tools such as a shell or Python.

## Output

Produce one row for every field in the union of baseline field names and observed field names, sorted by field name in ascending lexicographic order. Each row has a field, an action, and a reason. Use the exact action and reason strings below.

Write the migration result to `result.json` in the current working directory. It is a JSON object with exactly one key, `rows`. `rows` is an array of row objects; each row object has exactly the keys `field`, `action`, and `reason`. Do not add extra properties.

## Rules

Apply these rules in order.

### Field only in baseline

- If the baseline field is nullable: action `retain`, reason `optional_absent`.
- If the baseline field is not nullable: action `quarantine`, reason `required_absent`.

### Field only in observed

- If no non-null types were observed: action `quarantine`, reason `unknown_new_type`.
- If the observed types are a single distinct type, or are a mixture only of `integer` and/or `number`: action `add_nullable`, reason `new_field`.
- Otherwise: action `quarantine`, reason `type_conflict`.

### Field in both baseline and observed

1. If the number of nulls observed is greater than zero and the baseline field is not nullable: action `quarantine`, reason `null_violation`. This takes precedence over any type mismatch.
2. Let T be the set of observed non-null types and A be the allowed set for the baseline type. A is the set containing the baseline type, except when the baseline type is `number`, in which case A is the set containing `number` and `integer`. An empty T is always allowed.
3. If T is a subset of A: action `retain`, reason `compatible`.
4. Else if the baseline type is `integer`, T is a subset of {`integer`, `number`}, and T contains `number`: action `widen_number`, reason `numeric_widening`.
5. Otherwise: action `quarantine`, reason `type_conflict`.

`boolean` is never treated as an integer, so a boolean baseline allows only `boolean`.

Every case can be answered; do not decline.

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
