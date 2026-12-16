# [ ] semantic-open-grading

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

### PR #82 (fancasey, cf57): Add ten exam and automata tasks for cf57 and ys121

- Merged: no: install.sh now runs Python outside benchmark/ (reports/cf57/fetch_ela.py and prepare_digitization.py, the second with its own inline pypdf dependency), which downloads NYSED exam PDFs and writes them into tasks/regents-ela-grading and tasks/exam-digitization at install time; .gitignore keeps those case files out of git, so these tasks' starting files are not in the repo (.claude/manager.md: reject Python outside benchmark/). The checks themselves pass on the trial merge: ruff clean, `rm -rf .venv && bash install.sh` succeeds, every one of the ten tasks passes the 10-case check, bill-split and arena-elo-board still pass
- What changed: new task: skill estimate-panel-grades (score short CS answers per rubric criterion as the rounded mean of five human raters, or a level at least two raters chose), ATTRIBUTION.md, env/, solver verifiers/panel.py with the panel ratings in verifiers/ratings.csv, cases 001–010 with their starting files and verifiers/verifier_001–010.py
- Review points it touches: All fields are new. Verifier: deterministic, compares each digit with held human panel ratings; the 10-case check passes on the trial merge. The right answer is an estimate of human raters' judgment
- Your update:
