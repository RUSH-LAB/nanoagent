---
name: plan-a-meal
description: Pick the best dishes and servings for one breakfast, lunch or dinner from a recipe book and pantry, meeting nutrition limits and a diet.
---

# Planning a meal

People ask for one meal (breakfast, lunch or dinner) picked from their own recipe book: which dishes to make and how many servings of each. The meal has to fit their diet and their nutrition targets, it has to be cookable from what is in their pantry, and among the meals that manage all that, it has to be the best one by the rules below. Work only from their files and what they tell you.

## What they give you

They tell you which meal it is, their diets (every one of them applies), the most different dishes they will make, the most servings of any one dish, and limits on the meal's totals of calories, protein, carbs, fat, fibre or sodium. Each limit is "at least" or "at most" (also written "no more than"), and a nutrient can have both.

Their food sheet, a spreadsheet they keep of the label numbers and prices of what they buy, has one row per food. Calories, Protein (g), Carbs (g), Fat (g), Fibre (g) and Sodium (mg) are per 100 g, as on the labels. Price per kg is the shelf price in pounds, so a food's cost per 100 g is a tenth of it. Contains lists what the food contains, separated by commas, from meat, poultry, fish, shellfish, gelatine, animal rennet, dairy, egg, honey, gluten, tree nuts, peanuts, soy and sesame; an empty cell means none of them. Household measure, where it is filled in, is the measure off the label, such as `1 tbsp = 21 g` or `100 ml = 103 g`. A measure belongs to its own food: a tablespoon of honey and a tablespoon of olive oil weigh different amounts, and 100 ml of a liquid is only 100 g if its measure says so.

Their pantry list gives how much of each food they have, one food per line: grams or kilograms, millilitres or litres, or a count of pieces or slices. Anything not on it, they have none of.

Their recipe book has one recipe under each heading, and the heading is the recipe's name. There are two kinds of recipe:

- A dish is something they serve. It says which meals it is for and how the household rates it, and its ingredients are for one serving.
- A component is a sauce, dressing or base they cook in a batch and use inside other recipes; it is never served by itself. It says how many servings a batch makes, and its ingredients are for the whole batch. A component can use other components.

Each ingredient line names a food from the food sheet or a component, with an amount. Grams are used as they are; any other unit (ml, tbsp, pieces, slices, cloves) becomes grams through that food's household measure, and the pantry list's amounts become grams the same way. A component's amount is in servings of it. A line marked "(optional garnish)" is something the cook leaves out, so it counts for nothing at all: not the diet, the nutrition, the cost or the pantry.

## Which dishes are allowed

A dish can be in the meal only if it is for the meal asked for and nothing in it contains something one of their diets rules out. "Nothing in it" means every ingredient it contains: its own lines and those of every component it uses, however deep, leaving out optional garnishes. Go by the Contains column alone, never by what a dish or food is called. The diets rule out:

- vegetarian: meat, poultry, fish, shellfish, gelatine, animal rennet
- vegan: meat, poultry, fish, shellfish, gelatine, animal rennet, dairy, egg, honey
- pescatarian: meat, poultry, gelatine
- dairy-free: dairy
- egg-free: egg
- gluten-free: gluten
- nut-free: tree nuts, peanuts
- soy-free: soy
- sesame-free: sesame

## What a serving holds

One serving of a dish holds, for each nutrient, the sum over its ingredients: g grams of an ingredient give g/100 times its row's values, and a serving of a component holds its whole batch divided by the servings the batch makes, so using a servings of it gives a times that.

## What a meal takes from the pantry, and what it costs

A meal is at least one and at most the allowed number of different allowed dishes, each served a whole number of servings, from 1 up to the most allowed of one dish.

Components are cooked in whole batches. For each component, add up the servings of it the meal needs, from every serving of every dish and from every batch of any other component that uses it, and cook the smallest whole number of batches that covers that. A batch always takes its full ingredients from the pantry, even when some of it is left over, and a batch of a component that uses another component needs that one's servings in turn.

So the meal takes, of each ingredient, the grams on each dish's own lines times that dish's servings, plus the grams on each component's own lines times the batches of it cooked. A component's ingredients come out of the pantry only through its batches, never a second time through the servings that use it. The meal can be cooked only if it takes no more of any ingredient than is on hand.

Its cost is the cost of everything it takes from the pantry: for each food, the grams taken divided by 100, times its cost per 100 g.

## Which meals qualify, and which is best

A meal qualifies when it can be cooked from the pantry and meets every limit. Its total of a nutrient is the sum over its dishes of servings times one serving's value; leftovers of a batch are not eaten. A total exactly at a limit meets it. Work exactly, without rounding; with floating-point numbers, treat values within 0.000001 of each other as equal.

Of the meals that qualify, the best has the highest score, the sum of the ratings of the dishes it serves (a dish's rating counts once, however many servings of it there are), and among those the lowest cost. If several are still tied, any of them is right. Check every qualifying meal: the best-rated or most nutritious dishes do not always make the best meal. If no meal qualifies, there is no plan.

## Output format

Explain briefly which dishes you ruled out and why and how you found the best meal, then end the reply with `<answer>` on a line of its own, then one line per dish served, in any order, each the dish's name exactly as its heading in the recipe book, a colon and its number of servings, then `</answer>` on a line of its own. For example:

```
<answer>
Tomato soup: 2
Green salad: 1
</answer>
```

If no meal qualifies, the answer holds only the line `No plan`:

```
<answer>
No plan
</answer>
```
