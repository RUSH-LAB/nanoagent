# [ ] meal-plan-grocery

**Decision: Revise. The need is real (a week's shopping list from a meal plan and the pantry), but the skill never converts between volume, weight and counts, so the answers look wrong to a shopper: flour to buy in millilitres ("563 ml"), a 1 kg bag of flour flagged instead of "you have plenty" for 3/4 cup (case 004), and eggs flagged instead of "buy 3 more" because the custard recipe weighs them (cases 002 and 005). Use standard kitchen conversions (a cup of flour in grams, an egg about 50 g) so every ingredient can be added up, and check the answers read like a sensible shopping list**

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, grocery shopping

Difficulty: TBA
  - Reason: TBA

Skill summary: Someone says what they will cook this week and for how many people, and what is already in the fridge and cupboard; from the household's recipe book it works out how much of each ingredient the week needs (a recipe for 4 cooked for 6 needs one and a half times the amounts), takes away what is at home, and lists what to buy, flagging an ingredient it cannot add up because the amounts are in different kinds of units (eggs counted in one recipe and weighed in another)

Background (non-technical general description): Households that plan meals for a week work out a shopping list from the recipes they will cook and what they already have in the pantry. This requires adding up ingredient amounts across recipes and units such as cups, grams and counts, and subtracting what is already on hand

## [ ] Task prompt

- Example: This week I'm making pancakes for 6 on Saturday and an omelette just for me. I'd put tomato soup on the plan but nobody's home that night, so zero servings. In the pantry we've got half a litre of milk, 6 eggs, a teaspoon and a half of oil, 20 g of cheese, a 500 g bag of rice and 2 tomatoes. Our recipes are attached. What do I need to buy?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the household's own recipe book format and the units.csv table that is the only authority for unit factors
    - Why bundle: Any household that cooks from a recipe book can use it, and it works together with other meal skills
- Unique and specific to the task prompt: No
  - Reason: It works for any week plan and pantry
- Reasonable: No
  - Reason: Turning a meal plan into a shopping list is a real need, but the no-conversion rule gives answers a shopper would call wrong (flour in millilitres, a full bag of flour flagged)
- Why this specific skill: The amounts depend on the units table, the no-conversion-between-families rule and the flagging rule
- Could other common skills do it: No
  - Reason: The unit factors and the rule that flags ingredients that cannot be added up exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the shopping list and flags the prompt asks for. The expected lines are computed from the case's recipes.txt, the pantry and units.csv by rules.shopping in exact fractions, and the Buy and Flag line forms are in the skill's Output format
- Too vague, what it would miss: Not too vague; every Buy amount, unit and Flag line is compared exactly, and a repeated or missing line fails
- Corner cases: Names are lower-cased in the expected lines while the skill says "as the recipe book writes it", which is only safe because every recipe name is lower case. Lines are matched as exact text, so "Buy: egg  2 count" with two spaces fails. The pantry amounts are typed into each verifier by hand from the prompt (verifier_001.py:8)

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #56 (23saraw, NetID not given in the PR; Sara Wan): Add use cases 006-010 to bill-split, meal-plan-grocery, schema-call-check, tool-index and word-guess
- Merged: yes
- What changed: added use cases 006-010 (larger household recipe books; one case cooks from two books; one has a pantry item in a family the recipes do not use). verifiers/groceries.py: recipes() and expected() take the starting files to read (default recipes.txt), so a case can use two books; cases 001-005 and their expected answers unchanged. Skill unchanged.
- Review points it touches:
  - Decision (revise: no conversion between volume, weight and counts, so answers like flour in millilitres): not addressed; the skill and unit rules are unchanged.
  - Difficulty: PR's Codex pilot 10/10 right, 4.5 mean tool calls.
- Your update:
