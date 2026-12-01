---
name: count-ast-shingles
description: Counts k‑shingles of Python AST node types from a code snippet, with counts and ordering. Use when asked to compute AST shingles.
---

# Count ast shingles

## Objective

Given a Python code snippet and a shingle length `k`, compute the depth‑first preorder list of AST node type names, then count all distinct sequences of `k` consecutive node types (k‑shingles) with their occurrence counts. Report the full node list, the shingles, and the totals.

## Input

You receive the snippet (as a string) and the integer `k` in your message.

## Parsing

1. Parse the snippet as Python 3 code using the `ast` module (e.g., `ast.parse`).  
   - If parsing fails (SyntaxError), the snippet is not valid Python: **decline** (see below).
2. Walk the AST in depth‑first preorder: visit a node, then its children in the order of the node’s fields (as given by `ast.iter_child_nodes` or by traversing the fields).  
3. Record the class name of each visited node. These class names include `Module`, `Assign`, `Call`, `If`, `List`, `Name`, and other AST node classes.  
   - Do **not** include context objects like `Load`, `Store`, `Del`; they are not nodes and do not appear in the list.

## Shingle computation

Let `types` be the list of node type names you recorded.

- If `k` is not between 1 and 50 inclusive, **decline** (see below).
- If `len(types) < k`, there are no shingles:
  - `total = 0`, `distinct = 0`, `shingles` is empty.
- Otherwise:
  - Generate all slices `types[i : i+k]` with `i` from `0` to `len(types)-k`.  
  - Each distinct shingle is a tuple of `k` node type names.  
  - Count how many times each distinct shingle appears.  
  - Order the distinct shingles by the position of their first occurrence in the `types` list.

## Output

Produce the following results:

- `node_types`: the full list of node type names in preorder (excluding context nodes).
- `shingles`: a list of distinct shingles, each with:
  - `nodes` – the `k` consecutive node type names in that shingle,
  - `count` – the number of times that shingle occurs (an integer).
  The list is ordered by first occurrence.
- `total`: the number of all shingles, including repeats – that is `max(0, len(types)-k+1)`.
- `distinct`: the number of different shingles.

## Declining a case

A case cannot be answered when:
- The snippet is not valid Python (syntax error).
- `k` is outside the allowed range 1–50.

In either situation, write the refusal object described at the end of this skill to `answer.json`, and nothing else.

## Notes

- Parse the snippet exactly as given; do not modify, reformat, or “fix” it.
- Use standard Python and shell tools as you see fit.
- The shingle list must reflect the exact order of first appearance in the node type sequence.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "node_types": [
    "<string>"
  ],
  "shingles": [
    {
      "nodes": [
        "<string>"
      ],
      "count": <a whole number: how many times the shingle occurs in the node type sequence>
    }
  ],
  "total": <a whole number: how many shingles the sequence has>,
  "distinct": <a whole number: how many different shingles there are>
}
```

Its fields:

- `node_types` (list): The snippet's AST node type names in depth-first preorder, without Load, Store and Del contexts
- `shingles` (list): Each distinct k-shingle with its count, in order of first occurrence
  - `nodes` (list): The k consecutive node type names that make up the shingle
  - `count` (whole number): How many times the shingle occurs in the node type sequence
- `total` (whole number): How many shingles the sequence has
- `distinct` (whole number): How many different shingles there are

If the case cannot be done, by the rules above, write `{"refused": "<why>"}` to `answer.json` instead.
