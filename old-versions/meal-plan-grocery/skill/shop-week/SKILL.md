---
name: shop-week
description: Builds a one-week shopping list from meal plan, recipes, and pantry, in ml/g/count, flagging ingredients that cannot be combined. Use when weekly groceries need computing.
---

# Shop week

## Goal
Build a shopping list for the supplied week from its meal plan, recipes, and pantry. Final amounts are in standard units: ml for volume, g for weight, and count for count. Ingredients that cannot be combined are reported as flags, not bought items.

## Data and arithmetic
Work from the data in the message. You may use your own tools, such as a shell or Python. Use exact arithmetic with fractions throughout; do not round any intermediate value. Rounding is performed only in the final step below.

## Procedure
1. **Scale.** For each recipe line, multiply the listed amount by the number of servings planned for that meal divided by the number of servings the recipe makes. Scale each planned occurrence separately. A meal planned for 0 servings adds nothing.
2. **Convert.** Convert every scaled amount to the standard unit of its unit family using the supplied unit table: volume to ml, weight to g, count to count. The unit table is the only conversion authority. Never convert between families—no volume-to-weight or density conversions.
3. **Normalize names.** Lowercase every ingredient name and trim surrounding whitespace. Names match only when exactly equal after that. Singular/plural forms and similar words do not match.
4. **Sum need.** Sum each ingredient's amounts per unit family across the whole week. If an ingredient is needed in two or more families, flag it; do not combine those families.
5. **Apply pantry.** Sum pantry amounts per ingredient and family the same way. Ignore any pantry ingredient that no meal needs. If the pantry holds an ingredient in a family the week does not need it in, flag that ingredient. Otherwise subtract the pantry stock from the need. If nothing remains (zero or less), leave the ingredient off the shopping list. A flagged ingredient is never also a shopping-list entry.
6. **Round.** After all subtraction, round each remaining amount up to the next whole number; an already whole number stays. For flagged ingredients, round up the week's total need in each family and the pantry's stock in each family it holds, with nothing subtracted; if the pantry holds none, its pantry list is empty.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "items": [
    {
      "ingredient": "<the ingredient's name, lowercased and trimmed>",
      "amount": "<a whole number as a decimal string>",
      "unit": "<one of ml, g, count>"
    }
  ],
  "flags": [
    {
      "ingredient": "<the ingredient's name, lowercased and trimmed>",
      "needed": [
        {
          "amount": "<a whole number as a decimal string>",
          "unit": "<one of ml, g, count>"
        }
      ],
      "pantry": [
        {
          "amount": "<a whole number as a decimal string>",
          "unit": "<one of ml, g, count>"
        }
      ]
    }
  ]
}
```

Its fields:

- `items` (list): What to buy, one entry per ingredient
  - `ingredient` (text): The ingredient's name, lowercased and trimmed
  - `amount` (text): A whole number as a decimal string
  - `unit` (one of `ml`, `g`, `count`): The standard unit of the ingredient's family
- `flags` (list): The ingredients that cannot be combined, one entry per ingredient
  - `ingredient` (text): The ingredient's name, lowercased and trimmed
  - `needed` (list): The week's total need in each family, rounded up
    - `amount` (text): A whole number as a decimal string
    - `unit` (one of `ml`, `g`, `count`): The standard unit
  - `pantry` (list): The pantry's stock in each family, rounded up; [] when it holds none
    - `amount` (text): A whole number as a decimal string
    - `unit` (one of `ml`, `g`, `count`): The standard unit

List `items` sorted by `ingredient`, A to Z (plain character order, as Python's sorted() gives).
