# [ ] telecommunications-flight-booking-v1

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
- What changed: new task folder telecommunications-flight-booking-v1 (skill book-att-vendor-flight with AT&T's handbook as policy.txt; 10 cases; verifiers/rules.py and booking.py). It brings back telecommunications-flight-booking, dropped as not made fair (feedback/unreasonable/telecommunications-flight-booking.md; submissions/invalid.json: the case data never gave every input the reference read). The PR says every input the solver reads is now in the fare search or the prompt: local times, stops, air time, the traveller's original flight and the approvals given. The skill no longer states the rules: SKILL.md says to follow the handbook in policy.txt beside it (the company's real handbook, verbatim), describes the fare search file and defines the answer: one line, Booked: <option id> or Refused: <categories> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT); a refusal lists every category that applies, in any order; any option tied for cheapest is accepted. This departs from the write-task checklist item that the skill states every rule that decides the answer (the PR says so; PR #55 says the team has Prof. Anshumali's approval). The solver raises at a boundary the handbook leaves unsettled (such as exactly 2 hours), so no case sits on one.
- Review points it touches:
  - Decision (drop: not made fair): the PR addresses it by putting every solver input in the case data; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 8/10 right, 11.3 mean tool calls.
- Your update:
