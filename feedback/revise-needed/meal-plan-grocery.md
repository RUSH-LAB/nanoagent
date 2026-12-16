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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Revise: no conversion between volume, weight and counts, so answers like flour to buy in ml and a full bag of flour flagged | Still holds: the skill and units.csv are unchanged, and the new cases repeat the problem (006 flags flour for a 5 lb bag against recipes in cups; 008 buys "butter 180 ml") |
| Task prompt | Natural | Still natural: "Planning next week's food. Monday is turkey chili for the six of us with cornbread for 8 so there's leftovers..." (006) reads like a real message, with pantry items in the shopper's own units (a 5 lb bag, a stick of butter, two 28 oz cans) |
| Skills | plan-groceries with units.csv; amounts never convert between families; flag an ingredient needed or held in two families | Unchanged (no diff under skill/) |
| Verifier | Computed by rules.shopping from the case's recipes, pantry and units.csv; exact line match; pantry typed by hand per verifier | Same; groceries.py now reads several books (`recipes(case, books)`, groceries.py:34) so 007 can use two. Still computed by code from the case's files; no rule beyond the skill. Pantry still typed by hand (e.g. 008's "two 28 oz cans" as 56 oz, verifier_008.py:10) |
| Use cases | 001-005 | 001-010. New ones differ in plan and pantry (party scaling 008, two books 007, repeated meal 009, near-empty pantry 010), but the data is reused: 006, 008 and 007's "Hart family recipes.txt" are the same file, and 009 and 010 are the same notebook. 006, 007 and 009 each hinge on a flag caused by the no-conversion rule (butter, flour, basmati), so they test the questionable rule again rather than something new |
| Difficulty | TBA | Easy: the PR's Codex pilot got 10/10 with 4.5 tool calls on average; the expected lists are 13-21 lines, so most of the work is careful arithmetic |

- Open points from the staff review:
  - No conversion between volume, weight and counts (flour in ml, a bag of flour flagged, eggs flagged): still open; skill/plan-groceries/SKILL.md "## Units" still says "Amounts never convert between families", and the new cases add more of it: 006 expects `Flag: flour` for "a 5 lb bag of flour" (recipe flour in cups) and `Flag: butter` for "one stick of butter"; 007 `Flag: butter` for "a pound of butter"; 009 `Flag: basmati rice` for "about 3 cups of basmati" (book weighs it, 009/recipes.txt:16); 008 `Buy: butter 180 ml`. A shopper would not accept these as a shopping list.
  - Names lower-cased vs "as the recipe book writes it": still only safe because every ingredient line in every book is lower case (headings are title case but are recipe names, not ingredients).
  - Exact text match ("Buy: egg  2 count" fails): unchanged (groceries.py:64-74).
  - Pantry typed by hand into each verifier: unchanged; 006-010 do the same.
- New problems: the five new cases use only two recipe books between them (006 = 008 = 007's Hart book; 009 = 010), so the data is less varied than the case count suggests. The only `./run.sh check task=meal-plan-grocery` failure is the expected "exactly 001.json ... 005.json" line.
- **Suggested decision: revise-needed** — the PR added cases but did not touch the skill's no-conversion rule, which the staff review asked to fix, and three of the five new cases' answers depend on flags a shopper would call wrong.
