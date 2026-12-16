# [ ] tc82-habitual-be-tabulator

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
- What changed: New task: env/, skill/habitual-be-tabulator/SKILL.md, use-cases/001-010.json with their files/, verifiers/markers.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It tallies dialect markers (habitual be, negative concord, double modals and others from a marker sheet) per speaker, per transcript and overall in conversation transcripts, and flags speakers at or above a threshold the prompt gives (8, 5, 4); some cases ask for a subset of markers (007 habitual be only, 010 negative concord and double modals), and 004 leaves out quoted speech
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:
