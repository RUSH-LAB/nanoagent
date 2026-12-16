# [ ] bill-split

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, restaurant billing

Difficulty: Medium
  - Reason: The work is one exact-fraction script following the steps in the skill, with no files to read; the traps are the order of coupon, tax and tip, the treated guest, the person who ordered nothing and the cent-rounding rule

Skill summary: After a group meal, it works out how much each person owes, to the cent, so that the amounts add up exactly to the bill

Background (non-technical general description): When friends eat out together, splitting the bill fairly is fiddly: each person pays for what they ate, dishes that several people shared are divided between them, and tax and tip are added on top. There can also be a coupon for some dishes, a different tax on drinks, or a friend whose meal the others pay for, such as on their birthday. Rounding each share to the cent can leave the total a cent or two off, so someone has to absorb the difference. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: Three of us got pizza last night and I want to pay everyone back fairly. Priya and Tom split a margherita pizza for $18, Wes had a caesar salad for $11.50, and all three of us shared garlic knots for $7. Tax is 8.875% and we tipped 20%. What does each person owe?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who eats out in a group can use it, and it can work together with other money skills
- Unique and specific to the task prompt: No
  - Reason: It works for any group bill with shared dishes
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It turns a casual description of a group meal into exact shares that add up to the bill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each person's share and the total. The expected answer is computed with exact fractions in rules.py from the bill as each verifier writes it out from the prompt. Every rule and the A to Z answer format are in the skill
- Too vague, what it would miss: Not too vague; it compares every line to the cent, including who gets the extra cents
- Corner cases: Ties are broken with Python's name order (capitals before lowercase, accents last) while the skill says A to Z, which differs only for odd names. In case 002 the agent must work out that "I" is Marcus; a wrong reading fails. Otherwise none found

Feedback from human on verifiers:

TBA
