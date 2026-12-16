# [ ] tc82-cms-error-auditor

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
- What changed: New task: env/, skill/cms-error-auditor/SKILL.md, use-cases/001-010.json with their files/, verifiers/cms.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It audits a Count-Min Sketch's token estimates (estimates.csv, cms_config.json or .yaml) against exact counts from the raw capture shards it was built from, flagging underestimates and errors past epsilon times N; cases include a shard in the folder the sketch never ingested (004), a capture outage and a rerun ingest (007), and a shrunk sketch (010)
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:
