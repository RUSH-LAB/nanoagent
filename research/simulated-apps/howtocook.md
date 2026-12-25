# Specification: the simulated HowToCook app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-shopping`, `apps/howtocook/`. Read-only.

## Connector

**[worryzyy/HowToCook-mcp](https://github.com/worryzyy/HowToCook-mcp/tree/d702e22896b930146974dc3ab0eadf60cdcfeb04)** `d702e228`, the one Toolathlon uses. It has no licence file, so only its tool names and arguments are used; every description is ours, in English and Chinese. The recipes are [Anduin2017/HowToCook](https://github.com/Anduin2017/HowToCook)'s, in the public domain.

## Tools: all 5

`mcp_howtocook_getAllRecipes`, `mcp_howtocook_getRecipesByCategory`, `mcp_howtocook_getRecipeById`, `mcp_howtocook_recommendMeals`, `mcp_howtocook_whatToEat`

## Rules

| Rule | Source |
|---|---|
| Dishes = people + 1; as many of meat as without, or one more; over 8 people a fish; meat of different animals | HowToCook, `tips/如何选择现在吃什么.md` at `060a7433` |
| Week plan: breakfast people/5 dishes, lunch and dinner people/3 (2 or more), rounded up; at the weekend 1 or 2 more, meat and fish in turn; no recipe twice | the connector, `recommendMeals.ts` |
| A recipe is left out when an ingredient's name contains the text to avoid | the connector; the description says so |
| Amounts are added up only in the same unit, and not scaled to the people | the connector |

## Data a case supplies

`recipes`, in the form of the connector's `all_recipes.json` (322 recipes load; a case may hold a part of them):

```json
{"recipes": [{"id": "dishes-vegetable_dish-西红柿炒鸡蛋", "name": "西红柿炒鸡蛋的做法", "description": "...", "category": "素菜", "difficulty": 2, "servings": 1,
  "ingredients": [{"name": "西红柿", "quantity": null, "unit": null, "text_quantity": "- 西红柿 = 1 个", "notes": ""}],
  "steps": [{"step": 1, "description": "西红柿洗净"}]}]}
```

## Our choices

- The random picks come from the run's date and the number of the call.
- What no name fits is searched for by words in names, descriptions and ingredients; the answer says how many fit and shows the best 5.
- A name that two recipes have shows both. `recipeCount` counts recipes, not lines.
- A menu that is short of recipes says so. The aisles of the shopping plan are decided by our own list of words.

## After the review (25 December 2026)

- A food to avoid is looked for in everything a recipe says, not only in the names of its ingredients; one that no recipe has is refused (ours).
- The shopping list shows each recipe's own amount (ours). In `all_recipes.json` every `quantity` is null and every `servings` is 1, so a case about amounts or portions must correct them; tools such as 铁锅 are among the ingredients.
- The search knows 番茄 as 西红柿, leaves out 的做法, looks in the category, and says that the recipes are in Chinese.
