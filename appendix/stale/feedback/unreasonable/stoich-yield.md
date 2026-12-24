# [ ] stoich-yield

**Decision: Drop. Textbook chemistry homework (balance the equation, find the limiting reagent, compute the theoretical yield) any model solves without the skill, which only adds an atomic-weight table so the last decimal matches; it is course homework like the kw118 tasks, not a need for a skill**

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, chemistry

Skill summary: It balances a chemical equation, finds which starting material runs out first from the starting masses, and works out the most product that can form in grams

Background (non-technical general description): Stoichiometry is the part of chemistry that uses balanced chemical equations to work out how much of each substance reacts or forms. Chemistry students and lab chemists use it to find which reactant runs out first (the limiting reagent) and the theoretical yield, the most product the reaction could give

## [ ] Task prompt

- Example: Chem homework question: 10.0 g of propane, C3H8, is burned with 10.0 g of O2, giving CO2 and H2O. Balance the equation, tell me which reactant is limiting, and what's the theoretical yield of CO2 in grams?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It requires one fixed table of atomic weights, which is not the one a model remembers
    - Why bundle: Any chemistry student or lab can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any balancing and yield question, not just these reactions
- Reasonable: No
  - Reason: Textbook chemistry homework that tests the model's basic chemistry rather than a skill
- Why this specific skill: The exact weights, the tie rule and the rounding decide the last decimals of the answer
- Could other common skills do it: No
  - Reason: Other skills would use remembered weights and the yield would differ in the second decimal

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the coefficients, the limiting reagent and the yield the prompt asks for. They are computed from the formulas and the grams in the prompt by a parser and solver (formula.py, solver.py) with exact fractions and the pinned weights file. The format is in the skill
- Too vague, what it would miss: Not too vague; it compares all three lines exactly, so a wrong coefficient, limiting reagent or yield is rejected
- Corner cases: The yield is rounded through a float (float(grams):.2f), so an exact half at the third decimal could round differently, but none was found in the cases. The limiting reagent must be written as the prompt spells it, so CuSO4.5H2O instead of CuSO4·5H2O is rejected

Feedback from human on verifiers:

TBA
