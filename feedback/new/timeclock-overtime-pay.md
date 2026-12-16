# [ ] timeclock-overtime-pay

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

### PR #102 (pahchangarg, pp63): Pahchan Garg (pp63) - task submissions
- Merged: yes (new task). ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/ (no dependencies), skill/weekly-overtime-pay/SKILL.md, use-cases/001-010.json (relative dates) with files/ (one time-clock CSV export each, such as PayPeriod_Punches.csv, guard_shifts.csv, kitchen_timeclock.csv), verifiers/payroll.py (Decimal, half-up rounding) and verifier_001-010.py, each computing EXPECTED from the case's own CSV (003 takes the wages from the prompt). It works out weekly overtime pay from a two-week time-clock export: punches rounded to the nearest quarter hour, a meal break taken off shifts over 6 hours, a shift past midnight counted on its start date, missing punches, overtime per Sunday-to-Saturday week, not pooled over the two weeks
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: 002 ('took time off in the second, so I want to make sure that's handled right') and 006 ('Saturday night shifts that ran into Sunday morning') point at the rule each case tests; 008's prompt repeats the wage the export already holds
- Your update:
