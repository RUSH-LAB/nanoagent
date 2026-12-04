---
name: check-calls
description: Checks proposed tool calls against their JSON schemas and reports every rule each call breaks. Use it when validating a batch of tool calls.
---

# Check calls

## Job

You are given one batch of proposed tool calls and their tool schemas in the message. For each call, decide whether it is valid and identify every rule it breaks. A call is valid exactly when it breaks no rule.

## Data and tools

All data arrives in the message; you have no specialized tools or files. Use your own tools (a shell, Python, etc.) to parse and compute the answer. Answer every case from the data you are given.

## Parsing

- Parse each call's arguments and each schema as JSON.
- A schema is a flat JSON object with `"type": "object"`, a `"properties"` object, and a `"required"` array.
- Each property has a `"type"` of `string`, `integer`, `number`, `boolean`, or `array`.
- An array property has `"items"` with a scalar type.
- A string or integer property may have an `"enum"`.

## Rules

1. If a required parameter is absent from the call's arguments, report `MISSING_REQUIRED`.
2. For each argument value, use strict JSON types with no coercion.
   - `integer` means a JSON integer token; a value with a fractional part, an exponent, or a string is not an integer.
   - `number` means any JSON number, integer or decimal.
   - A boolean is never an integer or number; a numeric value is not a boolean.
   - `null` is the wrong type for every parameter, required or not. A required parameter given as `null` is `WRONG_TYPE`, not `MISSING_REQUIRED`.
3. An array must be a JSON array whose every item has the declared items type. Any number of bad items is one `WRONG_TYPE` for that parameter. An empty array is valid.
4. Check an enum only when the value has the correct type. A wrong-type value is `WRONG_TYPE` only, never `NOT_IN_ENUM`. Enum matching is exact and case-sensitive.
5. An argument name not present in the schema's properties is `UNKNOWN_PARAMETER`. Parameter names are case-sensitive; if the call spells a name differently from the schema, report the unknown spelling as written in the call and the required spelling as missing if the schema requires it.
6. A call is valid exactly when it has no violation. A call with no arguments to a tool with nothing required is valid.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "reports": [
    {
      "id": "<string>",
      "valid": <true or false: whether the call breaks no rule>,
      "violations": [
        {
          "parameter": "<the parameter's name, exactly as the call or the schema writes it>",
          "kind": "<one of MISSING_REQUIRED, WRONG_TYPE, NOT_IN_ENUM, UNKNOWN_PARAMETER>"
        }
      ]
    }
  ]
}
```

Its fields:

- `reports` (list): One report per call
  - `id` (text)
  - `valid` (true or false): Whether the call breaks no rule
  - `violations` (list): Every rule the call breaks, one entry per (parameter, kind); [] when valid
    - `parameter` (text): The parameter's name, exactly as the call or the schema writes it
    - `kind` (one of `MISSING_REQUIRED`, `WRONG_TYPE`, `NOT_IN_ENUM`, `UNKNOWN_PARAMETER`): The rule it breaks

List `reports` sorted by `id`, A to Z (plain character order, as Python's sorted() gives).

Within each report, list `violations` sorted by `parameter` (plain character order, so an uppercase letter comes before a lowercase one), then by `kind` A to Z.
