# [ ] college-savings

Author: vedant-80
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, personal finance

Difficulty: Medium
  - Reason: The agent writes a short script that follows the savings month by month and searches for the smallest monthly amount that pays every bill; the care is in the order of steps and the rounding, and in case 003, where the first bill is due now and the answer is an extra amount today instead

Skill summary: A parent says when their child starts college, how much they have saved and roughly what a year of college costs; it works out the smallest amount to save each month so every year's bill can be paid, allowing for savings growing and college getting more expensive, and says whether that fits what they can afford

Background (non-technical general description): Many families save for years ahead of college. Two things change while they wait: the money they put away earns some interest, and college gets more expensive every year. So "save $25,000 a year times four" is not the right target, and the monthly amount has to be worked out month by month until the last bill is paid. Parents ask this question all the time, often with a budget in mind such as "we can put in $600 a month". The exact way of working it out is summarized in the skill

## [ ] Task prompt

- Example: My son starts college in exactly ten years. We have $8,000 saved so far, and four years will cost roughly $25,000 a year in today's money. How much do we need to put away every month?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any family planning for college can use it, and it can work together with budgeting or tax skills
- Unique and specific to the task prompt: No
  - Reason: It works for any college savings question with these inputs
- Reasonable: Yes
  - Reason: Parents and students really need to know how much to save each month
- Why this specific skill: It fixes one way of doing the month-by-month math (the order of steps, rounding to the cent, and 5% growth and 4% price rise when the parent does not say), so there is one exact answer
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the six lines the prompt needs. The expected answer is computed by the solver in calculations.py from the numbers of each prompt (typed in each verifier, and they match the prompts), and every line format is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; all six lines are compared exactly, including the cents
- Corner cases: None found; case 003 covers the first bill due now, where no monthly plan works and the answer is the extra $4,204.62 needed today

Feedback from human on verifiers:

TBA
