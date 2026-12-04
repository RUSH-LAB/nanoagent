---
name: make-nutrition-label
description: Calculates per-serving nutrition values from a recipe's ingredients and writes the label JSON. Use when given a recipe and servings.
---

# Make nutrition label

## Job

You receive a recipe name, a serving count, and ingredient lines. Each ingredient line has a quantity, a unit, the ingredient's nutrient amounts per hundred grams, and the gram weight for cup/tbsp/tsp/piece when those units are used. Compute every per-serving declared nutrient value, then write one JSON label file.

## Convert to grams

Convert each line's quantity to grams:

- grams: use the quantity as-is
- kilograms: multiply by one thousand
- ounces: multiply by 28.349523125
- pounds: multiply by 453.59237
- cup/tbsp/tsp/piece: multiply by the listed gram weight for that unit

Total grams is the sum of all line grams.

## Nutrient totals

For each nutrient, multiply each line's grams by that ingredient's value per hundred grams, then divide by one hundred. Sum those values across all ingredient lines to get the recipe total.

Divide total grams and every nutrient total by the serving count. Keep eight decimal places before declaring.

## Rounding and declaration rules

Nearest N means round half up to the nearest multiple of N; ties go up.

- Serving size: nearest whole gram.
- Calories: below five -> zero; five through fifty -> nearest five; above fifty -> nearest ten.
- Total fat, saturated fat, trans fat: below half a gram -> zero; half a gram to under five -> nearest half gram; five or more -> nearest gram.
- Cholesterol: below two -> zero; two through five -> declare five with the less-than flag; above five -> nearest five.
- Sodium: below five -> zero; five through one hundred forty -> nearest five; above one hundred forty -> nearest ten.
- Total carbohydrate, dietary fiber, total sugars, added sugars, protein: below half a gram -> zero; half a gram to under one -> declare one with the less-than flag; one or more -> nearest one.

The less-than flag is true only for cholesterol declared as five and for that last group declared as one. It is false in every other row.

## Daily values

For each nutrient that has a daily value, compute:

declared amount ÷ daily value × 100

round half up to the nearest whole percent. A row with the less-than flag counts as zero for this.

Daily values:

- total fat: seventy-eight grams
- saturated fat: twenty grams
- cholesterol: three hundred milligrams
- sodium: two thousand three hundred milligrams
- total carbohydrate: two hundred seventy-five grams
- dietary fiber: twenty-eight grams
- added sugars: fifty grams

Trans fat, total sugars, and protein have no daily value; use null.

## Row order

Put the ten nutrient rows in this fixed order: total fat, saturated fat, trans fat, cholesterol, sodium, total carbohydrate, dietary fiber, total sugars, added sugars, protein.

## JSON label file

Create the file at the exact path `labels/silver-dollar-pancakes.json`, relative to your working directory. It is a JSON object with exactly these keys:

- `name`: the recipe name as given
- `servings`: the given serving count
- `serving_size_g`: the declared serving size in grams
- `calories`: the declared calories
- `rows`: the ten nutrient row objects in the fixed order above

Each row object has exactly these keys:

- `nutrient`: the nutrient identifier, with its unit shown by the suffix
- `amount`: the declared amount; for a less-than row, this is five or one
- `less_than`: the less-than flag
- `dv`: the daily-value percent, a whole number, or null for the three nutrients without one

The object saved in the file must match the submitted label exactly. Use a shell, Python, or any other tools you like to do the arithmetic and write the file.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "name": "<the recipe's name, e.g. Banana oat muffins>",
  "servings": <a whole number: how many servings the recipe makes, 1 to 100>,
  "serving_size_g": <a whole number: grams per serving>,
  "calories": <a whole number: calories per serving as declared>,
  "rows": [
    {
      "nutrient": "<one of total_fat_g, saturated_fat_g, trans_fat_g, cholesterol_mg, sodium_mg, total_carbohydrate_g, dietary_fiber_g, total_sugars_g, added_sugars_g, protein_g>",
      "amount": <a number: the declared amount per serving, rounded by the FDA rule; 5 or 1 when less_than>,
      "less_than": <true or false: true only for a 'less than 5 mg' (cholesterol) or 'less than 1 g' declaration>,
      "dv": <a whole number or null: % Daily Value, a whole percent, from the declared amount (0 when less_than); null for trans_fat_g, total_sugars_g and protein_g>
    }
  ],
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"
}
```

Its fields:

- `name` (text): The recipe's name, e.g. Banana oat muffins
- `servings` (whole number): How many servings the recipe makes, 1 to 100
- `serving_size_g` (whole number): Grams per serving
- `calories` (whole number): Calories per serving as declared
- `rows` (list): The 10 declared nutrients, one row each, in this order
  - `nutrient` (one of `total_fat_g`, `saturated_fat_g`, `trans_fat_g`, `cholesterol_mg`, `sodium_mg`, `total_carbohydrate_g`, `dietary_fiber_g`, `total_sugars_g`, `added_sugars_g`, `protein_g`): Which nutrient; its unit is the name's suffix, g or mg
  - `amount` (number): The declared amount per serving, rounded by the FDA rule; 5 or 1 when less_than
  - `less_than` (true or false): True only for a 'less than 5 mg' (cholesterol) or 'less than 1 g' declaration
  - `dv` (whole number or null): % Daily Value, a whole percent, from the declared amount (0 when less_than); null for trans_fat_g, total_sugars_g and protein_g
- `path` (text): The saved label file, labels/<slug of the name>.json, relative to your working directory
