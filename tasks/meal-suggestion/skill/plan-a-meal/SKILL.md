---
name: plan-a-meal
description: Pick the best dishes and servings for one breakfast, lunch or dinner from a recipe book and pantry, meeting nutrition limits and a diet.
---

# Planning a meal

People ask for one meal (breakfast, lunch or dinner) picked from their own recipe book: which dishes to make and how many servings of each. The meal has to fit their diet and their nutrition targets, it has to be cookable from what is in their pantry, and among the meals that manage all that, it has to be the best one by the rules below. Work only from their files and what they tell you.

## What they give you

They tell you, in their message or in a note of targets they attach, which meal it is, their diets (every one of them applies), the most different dishes they will make, the most servings of any one dish, and limits on the meal's totals of calories, protein, carbs, fat, fibre or sodium. Each limit is "at least" or "at most" (also written "no more than"), and a nutrient can have both.

Their nutrition list, `ingredients.csv`, has one row per ingredient. The `kcal`, `protein_g`, `carbs_g`, `fat_g`, `fiber_g`, `sodium_mg` and `cost_cents` columns are all per 100 g. The `tags` column says what the ingredient contains, separated by spaces, from meat, poultry, fish, shellfish, gelatin, animal_rennet, dairy, egg, honey, gluten, tree_nut, peanut, soy and sesame; an empty cell means none of them. The `measure` column, where it is filled in, is the household measure off the label, such as `1 tbsp = 21 g` or `100 ml = 103 g`. A measure belongs to its own ingredient: a tablespoon of honey and a tablespoon of olive oil weigh different amounts, and 100 ml of a liquid is only 100 g if its measure says so.

Their pantry list, `pantry.csv`, gives the grams of each ingredient on hand (`ingredient`, `on_hand_g`). Anything not on it, they have none of.

Their recipe book, `recipes.md`, has one recipe under each heading, and the heading is the recipe's name. There are two kinds of recipe:

- A dish is something they serve. It says which meals it is for and how the household rates it, and its ingredients are for one serving.
- A component is a sauce, dressing or base they cook in a batch and use inside other recipes; it is never served by itself. It says how many servings a batch makes, and its ingredients are for the whole batch. A component can use other components.

Each ingredient line names an ingredient from the nutrition list or a component, with an amount. Grams are used as they are; any other unit (ml, tbsp, pieces, slices, cloves) becomes grams through that ingredient's measure. A component's amount is in servings of it. A line marked "(optional garnish)" is something the cook leaves out, so it counts for nothing at all: not the diet, the nutrition, the cost or the pantry.

## Which dishes are allowed

A dish can be in the meal only if it is for the meal asked for and nothing in it carries a tag one of their diets rules out. "Nothing in it" means every ingredient it contains: its own lines and those of every component it uses, however deep, leaving out optional garnishes. Go by the tags alone, never by what a dish or ingredient is called. The diets rule out these tags:

- vegetarian: meat, poultry, fish, shellfish, gelatin, animal_rennet
- vegan: meat, poultry, fish, shellfish, gelatin, animal_rennet, dairy, egg, honey
- pescatarian: meat, poultry, gelatin
- dairy-free: dairy
- egg-free: egg
- gluten-free: gluten
- nut-free: tree_nut, peanut
- soy-free: soy
- sesame-free: sesame

## What a serving holds

One serving of a dish holds, for each nutrient, the sum over its ingredients: g grams of an ingredient give g/100 times its row's values, and a serving of a component holds its whole batch divided by the servings the batch makes, so using a servings of it gives a times that.

## What a meal takes from the pantry, and what it costs

A meal is at least one and at most the allowed number of different allowed dishes, each served a whole number of servings, from 1 up to the most allowed of one dish.

Components are cooked in whole batches. For each component, add up the servings of it the meal needs, from every serving of every dish and from every batch of any other component that uses it, and cook the smallest whole number of batches that covers that. A batch always takes its full ingredients from the pantry, even when some of it is left over, and a batch of a component that uses another component needs that one's servings in turn.

So the meal takes, of each ingredient, the grams on each dish's own lines times that dish's servings, plus the grams on each component's own lines times the batches of it cooked. A component's ingredients come out of the pantry only through its batches, never a second time through the servings that use it. The meal can be cooked only if it takes no more of any ingredient than is on hand.

Its cost is the cost of everything it takes from the pantry: for each ingredient, the grams taken divided by 100, times `cost_cents`.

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
