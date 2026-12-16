# [ ] meal-suggestion

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, meal nutrition

Difficulty: Hard
  - Reason: The agent has to rule out dishes by the diet through every ingredient, including those in sauces and bases, turn spoons, millilitres and pieces into grams with each food's own measure, cook sauces in whole batches that take their full ingredients from the pantry, and then search every combination of up to three or four dishes and servings for the best one, which is safest in code

Skill summary: Someone on a diet asks what to cook for one meal, giving their family recipe book (with everyone's ratings), a sheet of the nutrition label numbers and prices of their foods, and what is in the pantry; it picks which dishes and how many servings of each, so the meal fits their diet (such as vegetarian), their limits (such as at least 65 g of protein and at most 1600 calories) and what they have at home, choosing the best-rated meal and, on a tie, the cheapest; for example, a vegetarian dinner of paneer tikka with rice, a roast veg tahini bowl and two tahini side salads, or "no plan" when nothing fits

Background (non-technical general description): People who follow a diet or nutrition targets, such as limits on calories, protein or sodium, plan meals from their own recipes and what is in their kitchen. Meal-planning apps and dietitians help pick a combination of dishes that fits those limits and diets. The rules are summarized in the skill.

## [ ] Task prompt

- Example: I'm trying to plan tonight's dinner and I keep going round in circles. My dietitian has me vegetarian, with at least 65 grams of protein and 20 grams of fibre, and no more than 1600 calories. Our family recipe book with everyone's ratings is in the folder, with my food sheet and what's in the pantry. I don't want to cook more than three different dishes, or more than three servings of any one of them. What should I cook, and how many servings of each?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the household's own food sheet, pantry list and recipe book formats, including components and household measures
    - Why bundle: Anyone with a diet and nutrition targets can use it, and it works together with other food and health skills
- Unique and specific to the task prompt: No
  - Reason: It works for any meal request on these files
- Reasonable: Yes
  - Reason: Picking one meal that fits a diet, nutrition limits and the pantry is a real need
- Why this specific skill: The nutrition, cost and pantry use depend on the sheet's per-100 g numbers, the household measures and whole batches of components
- Could other common skills do it: No
  - Reason: The sheet's column meanings, the batch rule and the scoring and tie rules exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the meal the prompt asks for. optimal_plans in meals.py searches every allowed meal in exact fractions by the skill's rules and any optimal meal is accepted, and the Dish: servings and No plan lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it accepts only a meal that reaches the best rating and lowest cost, not any meal that fits the limits
- Corner cases: The score is the sum of the distinct dishes' ratings, so a meal with more dishes nearly always beats one with fewer; the best meals use the most dishes allowed (case 001: three dishes, one of them twice). That is the skill's stated rule and the prompts set the most dishes, so it reads as the person's own choice. Case 004 has no meal that fits, so the answer is No plan. Dish lines are matched with spaces allowed around the colon and a leading zero in servings, a looser form than the skill states. Dish names are case-sensitive. Ties are accepted correctly because every optimal plan is listed. The skill says to treat values within 0.000001 as equal, but the verifier is exact

Feedback from human on verifiers:

TBA
