---
name: find-route
description: Finds the cheapest route across a map of costed links. Use it when asked for the lowest-cost path between a start and a goal.
---

# Find route

## Job

Find the cheapest route from the start node to the goal node on a map. The map consists of nodes and links. Every link has a positive integer cost and can be used in either direction. A route is a simple path: it starts at the start node, ends at the goal node, and does not visit any node twice. The route's cost is the sum of the costs of the links it travels. Every case is answerable.

## What the case gives you

The case states the map's name, the start node, the goal node, how many nodes the map has, and every link with its cost. Take these values as the source of truth. You may use a shell or Python to compute the answer.

## Finding the cheapest route

- Treat every link as undirected with the cost given.
- Always expand from the node with the smallest known total cost so far.
- Keep going until every node has been accounted for, or until no unexplored node could lead to a route cheaper than the best route to the goal you already have.
- After choosing a route, add the link costs along that exact route to get its cost. Do not guess the cost.

## Conventions and tie-breaks

- If two or more routes are equally cheap, any such route is acceptable; do not spend effort picking among them.
- A real route that is dearer than the cheapest possible route is wrong.
- Costs are integers; no rounding is needed.
- Use the map's name exactly as the case gives it.
- Use node labels exactly as the case writes them.
- The route is reported with the start node first and the goal node last, each node appearing once in the order travelled. Report its cost as a whole number.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<one of orchard, quarry, foundry, harbour>",
  "route": [
    "<string>"
  ],
  "cost": <a whole number: what the whole route costs>
}
```

Its fields:

- `case` (one of `orchard`, `quarry`, `foundry`, `harbour`): The map the route crosses, as the task gave it
- `route` (list): The nodes travelled in order, the start first and the goal last, each one named once
- `cost` (whole number): What the whole route costs
