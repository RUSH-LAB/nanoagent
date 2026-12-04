---
name: make-change
description: Finds the fewest coins to make an exact amount, or reports impossible. Use it when given coin denominations and a target sum.
---

# Make change

## Goal  
Determine the fewest number of coins (each coin from a given set of values, usable any number of times) that sum exactly to a target amount. If no combination works, state that it cannot be made.

## Input  
You are given a list of coin values and a target amount. The coin values are each usable without limit.

## Rules  
- The amount must be made exactly; no rounding or approximation.  
- Find the fewest coins that sum to the target. If multiple sets use the same fewest count, any one is accepted; the order in which you list the coins does not matter.  
- If the target cannot be made exactly from any combination of the coin values, report that it is impossible, and give an empty list of coins.  
- A greedy approach (always taking the largest coin that fits) is not guaranteed to give the fewest coins and can get stuck when another choice would succeed. Reason about combinations rather than relying on greedy.

## Approach  
- Use any method you like (dynamic programming, breadth‑first search, or brute force) to find the minimum number of coins required.  
- Check all amounts from zero up to the target to decide feasibility and the minimum count.  
- If you cannot determine a definitive answer, make your best attempt and clearly indicate that you gave up, rather than submitting an incorrect answer as certain.

## Reporting  
- State whether the amount can be made exactly.  
- If it can, list the coin values that make the amount with the fewest coins; the order is irrelevant.  
- If it cannot, provide an empty list.  
- Also state whether you gave up: set that to true only if you could not solve it; otherwise false.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "possible": <true or false: whether the amount can be made exactly from the coins at all>,
  "coins": [
    <a whole number: integer>
  ],
  "gave_up": <true or false: true only if you could not solve it>
}
```

Its fields:

- `possible` (true or false): Whether the amount can be made exactly from the coins at all
- `coins` (list): The fewest coins that make the amount exactly, in any order; empty if impossible
- `gave_up` (true or false): True only if you could not solve it

List `coins` sorted from smallest to largest (numbers by value, text A to Z in plain character order).
