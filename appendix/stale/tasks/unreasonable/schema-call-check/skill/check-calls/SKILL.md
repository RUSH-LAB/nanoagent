---
name: check-calls
description: Check a model's logged tool calls against the tools' JSON schemas with strict typing, and report every rule each call breaks.
---

# Checking tool calls against their schemas

You get the tool definitions (`tools.json`: each tool's `name` and its `parameters` schema) and the logged calls (`calls.jsonl`: one call per line with its `id`, the tool `name`, and `arguments`, the JSON text the model wrote). Parse the arguments yourself, keeping track of how each number was written: `4` and `4.0` are different here. A schema is a flat object schema with `properties` and `required`. Each property has a `type` of `string`, `integer`, `number`, `boolean` or `array` (with an `items` scalar type), and a string or integer property may have an `enum`.

## Rules

1. **MISSING_REQUIRED**: a required parameter is absent from the arguments.
2. **WRONG_TYPE**, by strict JSON types with no coercion:
   - `integer` is an integer token only: `7`, not `7.0`, `7e0` or `"7"`.
   - `number` is any JSON number, integer or decimal.
   - A boolean is never an integer or a number, and a number is never a boolean.
   - `null` is the wrong type for every parameter. A required parameter given as `null` is WRONG_TYPE, not MISSING_REQUIRED.
3. An **array** must be a JSON array whose every item has the items type. Any number of bad items is one WRONG_TYPE for that parameter. An empty array is fine.
4. **NOT_IN_ENUM**: check the enum only when the value has the right type. A value of the wrong type is WRONG_TYPE only. Matching is exact and case-sensitive.
5. **UNKNOWN_PARAMETER**: an argument the schema doesn't have. Names are case-sensitive: `Room` for `room` is an unknown `Room`, and `room` is missing if required.
6. A call with no violation is valid, including a call with no arguments to a tool that requires nothing.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, one line per call in the log's order:

```
<answer>
call_1: valid
call_2: Limit UNKNOWN_PARAMETER, limit MISSING_REQUIRED
</answer>
```

Each line is the call's `id`, then `valid` or every violation as the parameter name exactly as written, a space, and the kind, separated by `, `. List them by parameter name in plain character order (uppercase before lowercase), then by kind A to Z.
