---
name: plan-rechecks
description: Plans exactly which cached checks must rerun after field changes and gives a valid order. Use this when given a dependency graph, cached flags, and changed fields.
---

# Plan rechecks

## Input you are given

You receive a directed acyclic graph of checks. For each check, you are told:

- its unique name,
- which other checks it directly depends on,
- which data fields it reads directly,
- whether it has a cached result.

You are also given the list of data fields that have changed.

Use only the supplied graph and field list. There is no other data to consult.

## Deciding which checks rerun

A check must rerun if either of these is true:

- it has no cached result, or
- it directly reads at least one changed field.

When a check reruns, every check that depends on it, directly or transitively, must also rerun. This propagation only moves downstream: a rerun never invalidates a cached ancestor, so ancestors are affected only if they independently meet the rule above.

A check is reused only if it has a cached result, does not directly read a changed field, and is not downstream of any rerun check.

## Producing the three lists

Produce three lists with these meanings:

- Rerun checks: exactly the checks that must rerun by the rule above, each listed once.
- Reused checks: exactly all other cached checks, each listed once.
- Execution order: every rerun check exactly once, placed after every rerun check it depends on.

Reused checks are considered already complete before the execution order begins, so they never appear in it.

Build the execution order step by step: at each step, of the rerun checks not yet placed whose rerun dependencies are all placed, take the one that comes first in the order the checks were given.

## Names and structure

All check names, dependency names, and field names are unique, nonempty, and have no surrounding whitespace. The graph is acyclic, so an execution order always exists.

Do not invent or omit any names. Use exactly the names supplied in the input.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "rerun_ids": [
    "<string>"
  ],
  "reused_ids": [
    "<string>"
  ],
  "execution_order": [
    "<string>"
  ]
}
```

Its fields:

- `rerun_ids` (list): Exactly the directly invalidated or uncached nodes and all their descendants
- `reused_ids` (list): Exactly the unaffected cached nodes
- `execution_order` (list): Every rerun node once, after each of its rerun dependencies

List `rerun_ids` sorted from smallest to largest (numbers by value, text A to Z in plain character order).

List `reused_ids` sorted from smallest to largest (numbers by value, text A to Z in plain character order).
