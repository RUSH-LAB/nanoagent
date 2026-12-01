---
name: plan-installation
description: Finds a valid installation order from dependency edges, or reports a cycle that blocks it. Use it whenever components must be installed prerequisite-first or a cycle must be identified.
---

# Plan installation

## Job

You are given a set of component IDs and directed dependency edges. Each edge says that the prerequisite must be installed before the dependent. Decide whether a valid installation order exists. If it does, provide one. If not, provide one actual directed cycle that prevents installation.

## Graph representation

- Read every dependency as a directed edge from prerequisite to dependent.
- The component list and edge list order are irrelevant.
- IDs are case-sensitive. Copy them exactly; do not case-fold, trim, or otherwise normalize them.
- The graph is exactly as supplied. Do not add, remove, or reorder edges.
- All graph data is in the message; no external data is needed.

## When an order exists

- If the graph is acyclic, the answer's kind is `order`.
- The order list must contain every declared component exactly once.
- For every edge, the prerequisite must appear earlier in the order list than the dependent.
- Write the order in one canonical form: repeatedly place, among the components whose prerequisites are all placed, the one whose ID sorts first by character code.
- An empty component set is valid and produces an empty order list.
- The cycle list is empty when kind is `order`.

## When a cycle exists

- If the graph contains any directed cycle, the answer's kind is `cycle`.
- The order list is empty when kind is `cycle`.
- The cycle list must be one simple directed cycle from the actual graph.
- A simple directed cycle starts at any component, follows actual edges through distinct internal components, and repeats the starting component as the last element.
- Every consecutive pair in the cycle list must be an actual edge, including the closing pair from the last element back to the first.
- A cycle anywhere in the graph counts, even in a disconnected part.
- Write the cycle in one canonical form: start it at the component on the cycle whose ID sorts first by character code (plain string comparison), then follow the edges from there. If the graph holds more than one simple cycle, report the one whose list, written that way, sorts first element by element.
- A self-loop from a component to itself is reported by listing that component twice, for example `[A, A]`.
- Downstream components that are blocked by a cycle but are not themselves on a cycle are not a cycle.

## Invalid input rules

- Duplicate or blank component IDs, surrounding whitespace, unknown edge endpoints, and duplicate edges are invalid input, not dependency cycles.
- Do not turn invalid input into a cycle result. Invalid input does not by itself create a directed cycle.

## Computation

- Construct the order or cycle yourself using whatever tools you have, such as a shell or Python.
- You are not required to avoid tools; use them freely to compute the result.
- There are no quantities, units, or rounding decisions. The data consists only of IDs and edges.
- Always return one of the two valid outcomes; do not refuse.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "kind": "<one of order, cycle>",
  "order": [
    "<string>"
  ],
  "cycle": [
    "<string>"
  ]
}
```

Its fields:

- `kind` (one of `order`, `cycle`)
- `order` (list): Every component once, prerequisites first; empty when kind is cycle
- `cycle` (list): Closed simple directed cycle, first ID repeated last; empty when kind is order
