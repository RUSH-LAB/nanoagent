# [ ] financial-covenant-screener

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, loan covenants

Difficulty: Easy
  - Reason: Each borrower needs two divisions; the care is in converting amounts given in thousands and millions, using only the tested year, and the edge cases (a missing figure or zero earnings make a test impossible, a ratio exactly on the limit passes)

Skill summary: A bank lends money to companies on condition that they stay healthy, for example "your debt must stay under 3.5 times what you earn in a year". Once a year the bank checks this: for each company it divides two numbers from the company's yearly figures and says whether the company still meets the condition (pass), breaks it (fail), or cannot be checked because a number is missing

Background (non-technical general description): When a bank lends money to a company, the loan agreement usually sets conditions the company must keep meeting, called covenants: for example, its debt must stay below 3.5 times its yearly earnings, and its earnings must be at least 3 times the interest it pays. Each year bank analysts take the companies' reported figures and check who still meets them, because a company that fails is a warning sign for the bank. The rules are summarized in the skill

## [ ] Task prompt

- Example: Can you run the FY2024 covenant tests on the borrowers in the attached spread export? Same terms for all four facilities, max total leverage of 3.50x and minimum interest coverage of 3.00x. I need each one's ratios and whether it's in compliance.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any lender or credit analyst can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any borrowers, year and covenant limits
- Reasonable: Yes
  - Reason: Lenders test leverage and coverage covenants every year
- Why this specific skill: It fixes the usual conventions: convert thousands and millions before dividing, a ratio exactly on the limit passes, and a missing figure or zero earnings means the test cannot be done
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each borrower's result and ratios and the overall result, as the prompt asks. The expected lines are computed by screen.py from the case's export (or the told figures), not pasted. The line format and rounding are in the skill's Output format
- Too vague, what it would miss: Not too vague; every line is compared exactly, including both ratios to two decimals
- Corner cases: The order of the lines is not checked (covenants.py check_screen only tests that each line is expected), which is more lenient than the skill. A negative ratio rounds away from zero (ROUND_HALF_UP), and the skill only says half up, but no case has such a ratio

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #87 (ce52-rice, hw105): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); skill and solver unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:
