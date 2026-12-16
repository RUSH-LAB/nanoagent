# [ ] yw251-rate-limit-replay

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
- What changed: new task: skill replay-rate-limits (replay an API gateway request log through a multi-tier token bucket with exact rational arithmetic, writing decisions.csv), env/, solver verifiers/limiter.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py; the PR says it replaces yw251's dropped tasks
- Review points it touches: All fields are new. Verifier: the 10-case check passes on the merged branch. Task prompt: 001 says "yesterday" in an absolute (not relative-dates) case
- Your update:
