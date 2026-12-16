# [ ] marketing-flight-booking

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

### PR #51 (swaharoy, sr112): Five Travel Policy Tasks
- Merged: yes
- What changed: new task (skill book-ipg-flight with Interpublic Group's travel policy 7.1-7.13 as policy.txt: group travel limits, destination risk ratings, fare types, the departure window, class of service; 10 cases; verifiers/rules.py and booking.py). The skill no longer states the rules: SKILL.md says to follow the handbook in policy.txt beside it (the company's real handbook, verbatim), describes the fare search file and defines the answer: one line, Booked: <option id> or Refused: <categories> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT); a refusal lists every category that applies, in any order; any option tied for cheapest is accepted. This departs from the write-task checklist item that the skill states every rule that decides the answer (the PR says so; PR #55 says the team has Prof. Anshumali's approval). The solver raises at a boundary the handbook leaves unsettled (such as exactly 2 hours), so no case sits on one.
- Review points it touches: every field is new (no earlier review).
  - Decision: same job as the alaska-aam60-flight-policy group (book or refuse a work flight under an employer's handbook).
  - Verifier: EXPECTED computed by rules.py from each case's fare_search.csv and prompt facts; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 9/10 right, 14.0 mean tool calls.
- Your update:
