# [ ] order-migration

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

### PR #67 (jwlieb, jwl10): Add five benchmark tasks for jwl10
- Merged: yes
- What changed: new task. Skill migrate-order-database (validate a version 1 SQLite order export in a stated order of checks and report the first blocking record, or build the version 2 orders.sqlite with the supplied tool skill/migrate-order-database/tools/init_database.py and vendor-schema.sql); env/ with no dependencies; 10 cases, each a legacy-orders.sqlite; the answer is an <answer> block (Ready with counts, or Blocked with order, line and issue) and, when ready, orders.sqlite; solver verifiers/migration.py, whose right_workspace runs the skill's tool to build the made-up right run. Per the PR's Codex pilot: 10.2 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:
