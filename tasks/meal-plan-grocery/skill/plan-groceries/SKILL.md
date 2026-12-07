---
name: plan-groceries
description: Build a week's shopping list from the household's meal plan, recipe sheet and pantry sheet, in ml, g and count, flagging ingredients that cannot be added up.
---

# Plan the week's groceries

The household keeps two sheets: the recipe sheet (one row per ingredient line: recipe, how many it serves, ingredient, amount, unit) and the pantry sheet (ingredient, amount, unit). The week's plan, each recipe and how many servings, comes from the person.

## Units

`units.csv`, beside this file, gives every unit's family (volume, weight or count) and its factor: how many of the family's standard unit (ml, g or count) one of it is. It is the only authority. Amounts never convert between families: no densities, no "an egg weighs 50 g", no "1 ml of milk is 1 g".

## The rules

Work in exact fractions and round only at the end.

1. Scale each recipe line by planned servings / the recipe's serves. A meal planned for 0 servings adds nothing.
2. Convert each scaled amount to its family's standard unit with the factor from `units.csv`.
3. Ingredient names match when they are equal after lowercasing and trimming spaces (" Milk " is milk; carrots is not carrot).
4. Add up each ingredient's need per family across the week, and the pantry's stock per ingredient and family the same way. A pantry ingredient no meal needs is ignored.
5. An ingredient is flagged, and never bought, when the week needs it in two or more families, or the pantry holds it in a family the week does not need it in.
6. Otherwise subtract the pantry's stock from the need. If nothing is left (zero or less), it is not bought. What is left is rounded up to the next whole number (12.25 ml becomes 13); a whole number stays.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own, in any order:

- one line per ingredient to buy: `Buy: <ingredient> <amount> <ml|g|count>`, the name lowercased and trimmed, the amount a whole number; or, when nothing is to be bought, the single line `Buy: nothing`;
- then one line per flagged ingredient: `Flag: <ingredient>`.

```
<answer>
Buy: flour 563 ml
Buy: onion 2 count
Flag: egg
</answer>
```
