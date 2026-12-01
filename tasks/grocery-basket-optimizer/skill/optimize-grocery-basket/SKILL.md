---
name: optimize-grocery-basket
description: Finds the cheapest grocery basket from a given catalog with stock, required tags, and amounts, or proves infeasible. Use it for basket optimization.
---

# Optimize grocery basket

## Task

You are given a complete catalog of grocery products and a list of requirements. The catalog is the only source of products, prices, stock, and dietary properties. You must choose whole packages to cover every required amount at minimum total cost, without exceeding stock, or determine that no such basket exists.

Do not invent or assume any products, prices, dietary properties, or stock. Do not search other shops. Work entirely in the stated currency and convert all money to integer cents.

## Catalog and requirements

Each product has an identifier, a unit, a stock limit, a price, and a set of tags. Each requirement has an item identifier, a set of required tags, and a required amount.

A package may be selected only if it belongs to the requested item and has all the tags required for that item. Extra tags are allowed. A package can only cover its own item; it cannot contribute to a different requested item.

Packages are indivisible. You cannot select a fraction of a package, and you cannot select more packages of a product than its stock.

## Units and conversions

Convert liters to milliliters exactly: 1 liter = 1000 milliliters. Convert kilograms to grams exactly: 1 kilogram = 1000 grams. Do all amount comparisons and coverage computations in the canonical unit: count for counted items, milliliters for liters, grams for kilograms.

Use exact integer arithmetic for money and for amounts.

## Feasibility and cost

A basket is feasible only if every requirement is covered by at least its required amount. Overbuying is allowed: selecting a package that supplies more than the remaining need is fine.

The goal is the minimum total cost in integer cents. If more than one basket has that minimum cost, any such basket is acceptable.

## Edge cases

If the requirement list is empty, the feasible basket is empty and costs zero.

If no allowed basket covers every requirement, report infeasible with no selected packages, a null total cost, and zero coverage for every requirement.

Malformed inputs or catalogs outside the documented bounds must fail explicitly.

## Computation

Use your own tools, such as a shell or Python, to compute the result. The data is provided in the conversation. There is no need for any external service.

## Output rules

When a feasible basket exists, list only selected packages with positive quantities, each with its quantity as a whole number at most its stock. Each selected package identifier must appear at most once, and the list must be sorted lexicographically by package identifier.

Coverage must be recomputed from the selected packages. List every requirement, sorted by item identifier. For each requirement, report the required amount, the covered amount, the surplus as the covered amount minus the required amount when positive, otherwise zero, and whether the requirement is satisfied.

If infeasible, give no selected packages, a null total cost, and every requirement with zero covered amount, zero surplus, and not satisfied.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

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
- `coverage` (list): Every requirement in item_id order, recomputed from the selections
  - `item_id` (text)
  - `unit` (one of `count`, `ml`, `g`): Canonical unit
  - `required_amount` (whole number)
  - `covered_amount` (whole number)
  - `surplus_amount` (whole number)
  - `satisfied` (true or false)
- `total_cost_cents` (whole number or null): Exact minimum if feasible; null with empty selections if infeasible
