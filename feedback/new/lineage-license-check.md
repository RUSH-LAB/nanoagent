# [ ] lineage-license-check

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

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: yes, with the conflict resolved by keeping the staff deletion of tasks/catalog-every-source (its files from the PR were removed); benchmark/config.yaml and run.py keep both openai/gpt-oss-120b and the PR's qwen/qwen3.7-flash, and harnesses/claude-onepass and reports/am555/, reports/fs72/ are in. Checks on the merged result: uv run ruff check . passes; ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task), and check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: New task: env/, skill/check-publication-license/SKILL.md, use-cases/001-010.json (each with lineage.yml, a catalog export CSV and a license-compatibility CSV), verifiers/lineage.py and verifier_001-010.py. It decides whether a derived dataset may be published under a license and who must be credited, from its lineage, the catalog and the team's compatibility table
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### PR #97 (Federico-Shih, fs72): fs72: task fixes, two new tasks, and claude-onepass's comparison on them
- Merged: yes, through PR #83: every commit of #97 is in #83, so after #83's merge nothing of #97 was left to merge
- What changed: same task changes as PR #83: New task: env/, skill/check-publication-license/SKILL.md, use-cases/001-010.json (each with lineage.yml, a catalog export CSV and a license-compatibility CSV), verifiers/lineage.py and verifier_001-010.py. It decides whether a derived dataset may be published under a license and who must be credited, from its lineage, the catalog and the team's compatibility table
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:
