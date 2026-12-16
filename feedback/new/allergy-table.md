# [ ] allergy-table

**Decision:**

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:

## Updates from student PRs

### PR #108 (mt180-01, mt180): Add five tasks (mt180): rumor-traceback, prompt-book, allergy-table, deposit-check, bed-plan
- Merged: no: the PR's tasks break README.md's task rules, and fixing them would mean rewriting the student's work. Starting files must hold real or realistic data, never seeded random filler: bed-plan's diaries repeat the same filler lines across cases ('Must sharpen the hoe.' 46 times, 'Pigeons at it.' 42), and prompt-book's 24 rehearsal reports per case are drawn from small pools ('The wet coat must not be actually wet' 40 times) over three scripts for ten cases. A verifier checks only what SKILL.md states: deposit-check's skill applies its rules in order with rule 1 'The item is not on the check-in report: nothing is owed', which gives £0 for Cleaning, but verifiers/deposit.py:49 decides Cleaning before rule 1 and owes £95-£180 in six cases. bed-plan's skill holds case data ('this spring, in 2027'; the solver's THIS_YEAR = 2027). ./run.sh check on the PR's tasks, in an uncommitted trial merge: The code checks pass: ./run.sh check, in an uncommitted trial merge, fails only on "use-cases/ must hold exactly 001.json ... 005.json" and check with its case list widened to 001-010 in memory passes every check for each of the PR's tasks; uv run ruff check . passes
- What changed: New task: env/, skill/check-allergens/SKILL.md, use-cases/001-010.json with files/ (recipes, supplier emails, delivery notes, an opening log, a menu), verifiers and verifier_001-010.py computing EXPECTED from the case's files. It judges each menu dish safe, 'without X' or not safe for a guest's allergens, tracing nested house recipes, dated recipe changes, which tub was opened from which delivery, dated supplier statements and shared-fryer cross-contact. Two restaurants, five cases each
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: 001, 004 and 007 all test mustard; supplier emails share one template (Product: / Contains: / Applies to deliveries from); the skill does not say whether a swapped-in ingredient keeps the old one's '(can be left off)' or '(fried)' mark (the solver drops it; no answer depends on it now)
- Your update:
