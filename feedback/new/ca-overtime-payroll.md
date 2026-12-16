# [ ] ca-overtime-payroll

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

### PR #68 (TheMissingPower, ll151): Add ca-overtime-payroll and whs-handicap-index
- Merged: no: the PR is one commit across five tasks and cannot be merged in part. Its complementary-or-contrastive cases 006-010 are built from the submission's made-up-language word sets, which the staff Revise decision replaces with real languages, and against the solver the staff rebuilt after the PR's base (47d2a858e, 7cf3bca14): on a trial merge all five fail to compute EXPECTED (verifier_006.py: phonology.solve(*WORDS, "k", "q") raises "ValueError: too many values to unpack (expected 2)", the same in 007-010). It also changes shortest-path-grid (unreasonable/, Drop) and word-ladder (visual-game/, Drop) without addressing their drop reasons. On the same trial merge the 10-case check passes for ca-overtime-payroll, whs-handicap-index, shortest-path-grid and word-ladder.
- What changed: new task, per the PR in place of the author's dropped json-repairer. Skill: each hourly employee's regular, overtime and double-time hours and gross pay for a California pay period from a time clock punch report; env/; 10 cases, each employees.csv and punches.csv (a cafe with a salaried manager who punched in, a care home with a Wednesday workweek and no seventh-day pay across two workweeks, a gym with four ten-hour days, a hotel with overnight audits split at midnight, a bar shift past midnight, a landscaping crew with two workers of the same last name); solver verifiers/payroll.py. It passes the 10-case check on a trial merge.
- Review points it touches: every field is empty (new task).
- Your update:
