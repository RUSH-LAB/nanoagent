# [ ] tc82-dialect-corpus-filter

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

### PR #91 (tr-c, tc82): Add 5 Autono-Linguist tasks (tc82)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/dialect-corpus-filter/SKILL.md, use-cases/001-010.json with their files/, verifiers/dialect.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It lists the original posts (not reposts) in captured social media stream files that use an active term of a dialect lexicon (lexicon.csv: term, region, category, status), filtered by the regions or categories the prompt asks for (004 pronouns of Pittsburgh, Philadelphia and the Southern US; 007 New England food terms; 010 a lexicon edited in Excel)
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:
