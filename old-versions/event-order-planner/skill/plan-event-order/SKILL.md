---
name: plan-event-order
description: Orders events after prerequisites in a directed graph, and detects cycles, missing prerequisites, or unknown graphs. Use it when asked for a valid event sequence.
---

# Plan event order

## Your task

You are given the identifier of a graph and, if that graph is known, a description of its events. Each event lists its direct prerequisites — other events in the same graph that must come before it. Produce a sequence containing every event exactly once, in an order where every event is placed after all of its direct prerequisites.

## Known and unknown graphs

Each case names one graph. The graph is known only if it belongs to the set of graphs for this task. If the given graph identifier is not one of those, do not try to order it. Report that the graph was not found.

## What makes an order valid

- The sequence contains every event from the graph exactly once.
- Every event appears after each of its direct prerequisites.
- Any sequence meeting these conditions is correct. There is no need to choose a particular valid sequence.

## What makes a valid order impossible

There is no valid order if any of the following is true:

- An event has itself as a direct prerequisite.
- An event has a direct prerequisite that is not one of the events in the graph.
- Following direct-prerequisite links from some event can eventually return to that event (a cycle).

If any of these occur, report that no valid order exists.

## How to compute the order

Use topological sorting. A simple version:

1. For each event, count how many direct prerequisites it has.
2. Collect the events whose direct-prerequisite count is zero. These can be placed immediately.
3. Repeatedly take one of those events, add it to the sequence, and for every event that has that event as a direct prerequisite, decrease its remaining prerequisite count.
4. If an event's remaining prerequisite count becomes zero, add it to the pool of placeable events.
5. Continue until all events are placed, or until no placeable event remains even though some events are unplaced. The latter means the prerequisite relation contains a cycle or a missing prerequisite.

Use Python, shell commands, or any available tool to carry this out.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of ordered, no_valid_order, no_graph_found>",
  "order": [
    "<string>"
  ]
}
```

Its fields:

- `status` (one of `ordered`, `no_valid_order`, `no_graph_found`): ordered when a valid order exists, no_valid_order when none can exist, no_graph_found when the graph is unknown
- `order` (list): Every event exactly once, each after all of its prerequisites; empty unless status is ordered
