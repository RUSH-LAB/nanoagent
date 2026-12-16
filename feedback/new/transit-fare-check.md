# [ ] transit-fare-check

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

### PR #53 (Easy-Bob, zs56): Tasks: use cases 006-010 for four tasks and the new transit-fare-check task (zs56)
- Merged: yes
- What changed: new task. Skill check-transit-fares: check a transit card's charges against a network's fares page (peak windows, transfers, refunded legs, daily and weekly caps). 10 cases on three fictional networks (Harbour Bay, Kestrel Ridge, Valemont Metro), each with a fares page (HTML) and a trip history (CSV); shared solver verifiers/fares.py (standard library only); env/ with no dependencies.
- Review points it touches: every field is new (no earlier review).
  - Verifier: EXPECTED computed by fares.py from each case's fares page and trip history; no model.
  - Difficulty: PR's Codex pilot 10/10 right, 6.4 mean tool calls.
- Your update:
