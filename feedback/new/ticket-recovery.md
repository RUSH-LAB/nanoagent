# [ ] ticket-recovery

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
- What changed: new task. Skill recover-ticket-state (restore a ticket queue to a requested commit from a backup catalog, snapshot exports and overlapping journal archives, or say why recovery is blocked: no verified snapshot, a missing or a conflicting commit); env/ with no dependencies; 10 cases, each with backup_catalog.csv, snapshots/*.csv and journal/*.jsonl; the answer is a saved tickets_restored.csv and recovery_manifest.json; solver verifiers/recovery.py. Per the PR's Codex pilot: 6.7 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:
