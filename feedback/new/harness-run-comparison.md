# [ ] harness-run-comparison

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

### PR #48 (aneesha2500, an127): Tasks of an127: cases 006-010 for four tasks, a rounding fix, and new task harness-run-comparison
- Merged: yes
- What changed: new task (replaces the dropped mbpp-verified-solver). Skill compare-harness-runs: from RUSH Lab benchmark run exports (runs.json), per harness passes/scored, unscored, mean input/output tokens, mean time per case and input-token change against a baseline; a case's result is its last attempt, a case with no verdict is unscored and out of every mean, harnesses pooled over all exports. 10 cases with real run exports (one to six runs.json each), shared solver verifiers/compare.py, env/ with no dependencies.
- Review points it touches: every field is new (no earlier review).
  - Verifier: EXPECTED = compare.summary(case, baseline) computed from the case's runs.json files; no model.
  - Difficulty: PR's Codex pilot 10/10 right, 6.2 mean tool calls.
- Your update:
