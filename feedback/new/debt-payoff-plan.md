# [ ] debt-payoff-plan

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

### PR #92 (vedant-80, vjb5): vjb5: use cases 006-010 for three tasks, and two new tasks (debt-payoff-plan, tax-refund-estimate)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task replacing the author's dropped etf-finder and houston-concerts: env/, skill/plan-debt-payoff/SKILL.md, use-cases/001-010.json each attaching the person's own debt CSV (headings vary; a totals row and paid-off debts are left out), verifiers/debts.py simulating the skill's month loop, avalanche by default or snowball when asked, and verifier_001-010.py naming each CSV's column headings and the monthly amount from the prompt. Author's pilot: codex 10/10
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### PR #93 (vedant-80, vjb5): vjb5: dsh-pyrun harness (run_python tool), gpt-oss-120b model, and final report
- Merged: yes (it adds harnesses/dsh-pyrun, a dsh variant with an MCP run_python tool, the model openai/gpt-oss-120b on DeepInfra in benchmark/run.py and benchmark/config.yaml, and reports/vjb5/). Checks on the merged result: uv run ruff check . passes; this task passes check with the case list widened to 001-010, and plain check fails only on the expected 001-005 line
- What changed: no task change beyond PR #92: it carries #92's task commits, identical to what #92 merged
- Review points it touches: none beyond PR #92's
- Your update:
