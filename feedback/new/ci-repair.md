# [ ] ci-repair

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
- What changed: new task. Skill fix-ci-workflow (repair a GitHub Actions workflow after a CI failure, using the repository's CONTRIBUTING.md, its package locations and the failed run log: root permissions contents: read, the listed events, the guide's runner, the two pinned actions, the install command and the listed checks); env/ with pyyaml 6.0.3; 10 cases, each a small repository checkout (.github/workflows/ci.yml, CONTRIBUTING.md, ci-failure.log and one or two Python packages); the answer is the edited ci.yml; solver verifiers/workflow.py parses the YAML and checks it, and runs nothing. Per the PR's Codex pilot: 7.4 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:
