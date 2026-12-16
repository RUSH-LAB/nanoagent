# [ ] tc82-text-stream-cleaner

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
- What changed: New task: env/, skill/text-stream-cleaner/SKILL.md, use-cases/001-010.json with their files/, verifiers/cleaner.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It runs a configured cleaning pipeline (pipeline_config.json, protected_terms.txt, stopwords.txt) over captured social media stream shards, writes the cleaned shards where the config says, keeps protected dialect terms, and reports each shard's tokens before and after and the total; cases include a rate-limited capture that wrote no posts and a shard where every post is dropped (004)
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:
