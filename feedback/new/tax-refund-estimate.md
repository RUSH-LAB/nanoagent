# [ ] tax-refund-estimate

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
- What changed: New task replacing the author's dropped etf-finder and houston-concerts: env/, skill/estimate-federal-tax/SKILL.md, use-cases/001-010.json (facts in the prompt, no files), verifiers/tax.py and verifier_001-010.py calling estimate() with the prompt's facts in cents. It estimates a 2025 federal refund for single, joint and head-of-household filers: standard or itemized deduction ($40,000 SALT cap), brackets, 0%/15% on qualified dividends and long-term gains, the $3,000 loss limit, and the child tax credit with its refundable part. The skill does not cover the earned income tax credit and does not say so (the PR states this as a known limit): cases 002 (joint, $61,000 wages, three children), 003 (head of household, $47,800, one child) and 008 (single, $14,200, no children) describe filers who would claim it, so EXPECTED there is below the person's real refund. Author's pilot: codex 10/10
- Review points it touches: New task with no staff review yet; every field above is empty. For the Verifier and Task prompt fields: the earned income tax credit gap above (cases 002, 003, 008)
- Your update:
