# [ ] refill-too-soon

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

### PR #111 (aw153-rice, aw153): PI-Repl Task and Test Case Additions (aw153 and zf28)
- Merged: no: the PR breaks README.md's rule that starting files and prompts are real or realistic, never filler made for the task, and fixing it would mean rewriting the student's work: citation-field-mismatch's files/006/references.txt holds '2. Nobody AB. A paper that was never published anywhere. Not A Journal. 1999;1(1):1-2. doi:10.1234/comp580-not-a-real-paper' (it names the course), pubmed-full-text-available 006 asks about 'PMID 99999999, PMID 1234567 … One of those numbers may be a typo', and refill-too-soon's cases are 2-5 row logs each built for one rule with a sentence pointing at it. citation-field-mismatch is also the job of citations-not-on-pubmed (same author, the same DOI/ecitmatch lookup). The PR is decided whole, so this task's changes are not merged either. The code checks pass: ./run.sh check, in an uncommitted trial merge, fails only on "use-cases/ must hold exactly 001.json ... 005.json" and check with its case list widened to 001-010 in memory passes every check for each of the PR's tasks; uv run ruff check . passes
- What changed: New task: env/, skill/check-early-refills/SKILL.md, use-cases/001-010.json with files/NNN/dispensing.csv, verifiers/refill.py and verifier_001-010.py computing EXPECTED from the case's log. It marks each row of a dispensing log as a first fill, an allowed refill, a too-soon refill or unusable under the clinic's days-supply rule
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: each log has 2-5 rows built for one rule, with a prompt sentence pointing at it (003 'One refill was kicked back', 009 'printed these out of order', 010 'a leap year'); the skill has a rejected too-soon fill still set the next window; '10 mg' and '10mg' are different strengths; 002 and 003 have the same structure and answer
- Your update:
