# [ ] library-fines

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

### PR #58 (chloep23, NetID not given in the PR; Chloe Park): Chloe Park: added library-fines task and cases 006–010 for four existing tasks
- Merged: yes
- What changed: new task (replaces the dropped tool-index-selector). Skill check-library-fines: from a library account history and the library's fines page, what a patron owes (renewals, closed days, grace period, per-item maximums, lost items, payments). 10 cases across libraries (Oakridge, Lakeside, Brookhaven, ...); shared solver verifiers/library.py; env/ with no dependencies.
- Review points it touches: every field is new (no earlier review).
  - Verifier: EXPECTED computed by library.py from each case's files; no model. Check passes on 10 cases.
  - Difficulty: PR's Codex pilot over 4 mean tool calls (4.2-6.9 range given).
- Your update:
