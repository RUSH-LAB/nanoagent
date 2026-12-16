# [ ] nutrition-facts-label

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, nutrition labeling

Difficulty: Medium
  - Reason: The agent has to turn cups, spoons and whole eggs into grams, add up eleven nutrients per serving exactly, then apply the FDA's different rounding rule for each nutrient (such as "less than 5 mg" of cholesterol, or fat to the nearest half gram under 5 g) and work the % Daily Value from the rounded amount, where one slip changes a line of the label

Skill summary: A small food seller (a cafe, a farmers market stall, a bake sale) needs the Nutrition Facts label for one of their recipes; from the recipe and a sheet of each ingredient's nutrition per 100 g (USDA values), it works out the amounts per serving and rounds each one the way the FDA requires, with its % Daily Value; for example, a serving of silver dollar pancakes comes to 320 calories, 11 g of fat (14%) and 115 mg of cholesterol (38%)

Background (non-technical general description): In the United States, packaged foods carry a Nutrition Facts panel, and the FDA sets how each value must be rounded and reported. Food makers, small producers and recipe developers need to work out a per-serving panel from their ingredients. The rules are summarized in the skill.

## [ ] Task prompt

- Example: I'm putting my silver dollar pancakes on the cafe menu and need the per-serving Nutrition Facts. The recipe and our ingredient sheet with the nutrient values are attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who sells food in the US can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any recipe and any ingredient sheet
- Reasonable: Yes
  - Reason: Food sellers do need a Nutrition Facts panel for their products
- Why this specific skill: It sets out the FDA's rounding rules for each nutrient (21 CFR 101.9) and the Daily Values, which a model easily misremembers
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the panel the prompt asks for. The expected lines are computed by declare() in verifiers/label.py from each case's ingredient sheet and recipe (for case 002 the recipe lines are typed in from the prompt). Every line it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all twelve lines, so one wrong rounded value or % DV fails
- Corner cases: Lines are compared ignoring case and spaces around colons, commas and percent signs, so total fat : 4.5 g , 6 % passes though the skill gives an exact layout

Feedback from human on verifiers:

TBA
