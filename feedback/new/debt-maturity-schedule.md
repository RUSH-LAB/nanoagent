# [ ] debt-maturity-schedule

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

### PR #87 (ce52-rice, ce52): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: new task: skill analyze-debt-maturities, env/, solvers verifiers/debt_analysis.py and debt_schedule.py (Apple, Amazon, Microsoft maturity extracts), cases 001–010 with their starting files and verifiers/verifier_001–010.py
- Review points it touches: All fields are new. Task prompt: short analyst questions over one attached filing CSV each. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases; verifier_001 parses its CSV and reads the reply with its own code rather than the shared solver
- Your update:
