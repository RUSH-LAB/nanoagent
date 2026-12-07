---
name: make-nutrition-label
description: Work out a recipe's per-serving US Nutrition Facts panel from an ingredient nutrient sheet, rounded by the FDA's rules.
---

# Making a Nutrition Facts panel for a recipe

You get a recipe (its ingredient lines and how many servings it makes) and an ingredient sheet, a CSV with one row per ingredient: its name in `ingredient`, its nutrients per 100 g (`calories`, `total_fat_g`, `saturated_fat_g`, `trans_fat_g`, `cholesterol_mg`, `sodium_mg`, `total_carbohydrate_g`, `dietary_fiber_g`, `total_sugars_g`, `added_sugars_g`, `protein_g`) and the grams in one `cup_g`, `tbsp_g`, `tsp_g` and `piece_g` (one whole item: an egg, a banana, a garlic clove). Work in code with exact fractions, never rounding until the end.

## Amounts per serving

1. Each recipe line is an amount, a unit and an ingredient ("3/4 cup all-purpose flour"), or an amount and a whole item ("2 eggs", "3 garlic cloves", the sheet's `piece_g`). Amounts may be fractions or mixed numbers (`1 1/2`). Weights in g, kg, oz (28.349523125 g) or lb (453.59237 g) need no sheet column.
2. A line's grams are its amount times the unit's grams. Its nutrients are its grams times the sheet's value per 100 g, divided by 100.
3. Sum the lines, then divide every total, the grams included, by the servings.

## Declaring each value (21 CFR 101.9)

"Nearest N" rounds the exact per-serving amount to a multiple of N, a tie going up (2.25 g of fat is 2.5 g). Compare the exact amount with each bound.

- Serving size: grams, nearest 1.
- Calories: under 5 → 0; 5 to 50 → nearest 5; above 50 → nearest 10.
- Total fat, saturated fat, trans fat: under 0.5 g → 0; 0.5 to under 5 g → nearest 0.5; 5 g or more → nearest 1.
- Cholesterol: under 2 mg → 0; 2 to 5 mg → "less than 5 mg"; above 5 mg → nearest 5.
- Sodium: under 5 mg → 0; 5 to 140 mg → nearest 5; above 140 mg → nearest 10.
- Total carbohydrate, dietary fiber, total sugars, added sugars, protein: under 0.5 g → 0; 0.5 to under 1 g → "less than 1 g"; 1 g or more → nearest 1.

## % Daily Value

% DV is the declared amount (not the exact one) divided by the daily value, times 100, to the nearest whole percent, a tie going up: 2.5 g of saturated fat is 12.5%, so 13%. A "less than" amount counts as 0. Daily values: total fat 78 g, saturated fat 20 g, cholesterol 300 mg, sodium 2300 mg, total carbohydrate 275 g, dietary fiber 28 g, added sugars 50 g. Trans fat, total sugars and protein have no % DV.

## Output format

End your reply with the panel inside `<answer>` and `</answer>`, exactly these twelve lines in this order:

```
Serving size: 85 g
Calories: 210
Total Fat: 4.5 g, 6%
Saturated Fat: 1.5 g, 8%
Trans Fat: 0 g
Cholesterol: less than 5 mg, 0%
Sodium: 95 mg, 4%
Total Carbohydrate: 38 g, 14%
Dietary Fiber: less than 1 g, 0%
Total Sugars: 15 g
Added Sugars: 12 g, 24%
Protein: 4 g
```

Each amount is the declared one, written as a plain number (`2.5`, not `2.50`) with its unit, or `less than 5 mg` / `less than 1 g`; each % DV is a whole number with `%`, and the lines without a % DV have none. Nothing else goes inside the block.
