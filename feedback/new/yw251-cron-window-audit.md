# [ ] yw251-cron-window-audit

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

### PR #78 (RixinLiu, yw251): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: new task: skill audit-cron-windows (expand 5-field UTC cron schedules over an audit window and report the non-exempt runs that overlap maintenance blackouts), env/, solver verifiers/cron_audit.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py; the PR says it replaces yw251's dropped tasks
- Review points it touches: All fields are new. Verifier: the 10-case check passes on the merged branch
- Your update:
