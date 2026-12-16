# [ ] tc82-transcript-normalizer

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
- What changed: New task: env/, skill/transcript-normalizer/SKILL.md, use-cases/001-010.json with their files/, verifiers/timeline.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It merges Zoom VTT transcripts, WhatsApp chat exports, Discord CSV exports and field transcripts into one chronological UTC timeline with every speaker under their study ID from a roster; the phone's time zone is told in the prompt (004 spans the night daylight saving time starts in Chicago; 010 has two overlapping WhatsApp exports)
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:
