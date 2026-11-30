---
name: optimize-grocery-basket
description: Finds the cheapest set of packages from a given catalog that covers every requested item amount, or proves it impossible. Use it when optimizing a grocery basket from a fixed product list.
---

# Optimize grocery basket

## Task

Given a complete catalog of products and a list of required items with amounts, choose whole packages to buy, within the stock available, so that every required item is covered (amount bought ≥ amount required), minimizing the total cost in the currency provided. If no such selection exists, the answer is “infeasible”.

## Input data

- The catalog is complete: it lists every available product, its price, its package size in a canonical unit, the stock (how many packages can be bought), and which items it belongs to.
- Each product may have a set of tags. Each required item specifies which tags its chosen packages must have.
- The only costs are the listed package prices; there are no shipping, discounts, or other fees.

## Rules

- Use only the supplied data. Never invent products, prices, stock, sizes, or tags.
- A package can be selected only if it belongs to a required item and has **every** tag required for that item. Extra tags are allowed.
- Packages are indivisible – you can only buy whole packages, and you cannot buy more than the stock for any package.
- You may overbuy: buying more than the required amount is fine.
- Any minimum-cost selection is acceptable; ties do not need a special rule.

## Units and amounts

- The canonical units are count (pieces), milliliters (ml) and grams (g). Use these units for all comparisons and reporting.
- Convert all given amounts to the canonical unit exactly:
  - liters → ml (1 L = 1000 ml)
  - kilograms → g (1 kg = 1000 g)

## Optimization

- Compute the minimum total cost, in the currency’s smallest unit (integer cents, if that is the unit of price). The answer must give that exact minimum.
- You may use any method (e.g., dynamic programming, integer linear programming, brute force within bounds) to find the optimum.
- If there is no feasible basket, the answer must clearly state infeasibility, with an empty selection list, no cost, and zero coverage for every requirement.

## Output guidelines

- List which packages you would buy, with the quantity of each. Only include packages you actually buy (positive quantity), each package once, sorted by package_id, A to Z.
- List coverage for **every** required item, sorted by item_id, A to Z (not in the order the request gives them): the amount required, the amount covered, the surplus (the amount you bought beyond required, never negative), and whether that item is satisfied.
- The answer must be internally consistent: the coverage numbers must be recomputed from the selected packages.
- The total cost must be the sum of (price × quantity) for all selected packages, in integer cents.

## Edge cases

- The requirement list may be empty: in that case the empty basket is feasible and costs zero.
- A requirement might be impossible to satisfy due to missing tags, insufficient stock, or no product; then the whole problem is infeasible.

## Computing the answer

You have the catalog and requirement list in your message. You may use any tool you like (shell, Python, etc.) to parse the data, set up the optimisation, and compute the result. Write the logic in a clear, reproducible way. The final answer must follow the structure described above – feasibility, chosen packages with quantities, coverage for all required items, and the minimum cost (or null when infeasible).

## Your answer

Write `answer.json` in the current directory: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "feasible": "<true or false, not text: false only if no allowed basket covers every requirement>",
  "currency": "<string>",
  "selections": [
    {
      "package_id": "<string>",
      "quantity": "<a whole number, not text: positive integer, at most the package stock>"
    }
  ],
  "coverage": [
    {
      "item_id": "<string>",
      "unit": "<one of count, ml, g>",
      "required_amount": "<a whole number, not text: integer>",
      "covered_amount": "<a whole number, not text: integer>",
      "surplus_amount": "<a whole number, not text: integer>",
      "satisfied": "<true or false, not text: boolean>"
    }
  ],
  "total_cost_cents": "<a whole number, not text: exact minimum if feasible; null with empty selections if infeasible, or null>"
}
```

Its fields:

- `feasible` (true or false): False only if no allowed basket covers every requirement
- `currency` (text)
- `selections` (list): Unique selected IDs in lexicographic order; zero quantities omitted
  - `package_id` (text)
  - `quantity` (whole number): Positive integer, at most the package stock
- `coverage` (list): Every requirement sorted by item_id A to Z, recomputed from the selections
  - `item_id` (text)
  - `unit` (one of `count`, `ml`, `g`): Canonical unit
  - `required_amount` (whole number)
  - `covered_amount` (whole number)
  - `surplus_amount` (whole number)
  - `satisfied` (true or false)
- `total_cost_cents` (whole number or null): Exact minimum if feasible; null with empty selections if infeasible
