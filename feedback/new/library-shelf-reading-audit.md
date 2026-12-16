# [ ] library-shelf-reading-audit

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

### PR #100 (WyattBellinger, wb20): Wb20 task cases
- Merged: yes (new task, replacing the student's dropped citibike-nearby). ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/audit-library-shelves/SKILL.md, use-cases/001-010.json with files/ ('Catalog shelf list.csv' and 'Shelf scan 01.csv', in 010 also 'Shelf scan 02.csv'), verifiers/shelf_audit.py and verifier_001-010.py, each computing EXPECTED from the case's own files. A librarian compares a handheld shelf scan with the catalog export and saves 'Shelf audit.csv': unknown barcodes, wrong collection, status mismatches, duplicate scans, available copies missing from the scan, and breaks in call-number order (Dewey number, author mark, year, volume, copy). Cases on a cookbook shelf, seed library, textile arts, a history alcove, music, a returned display (006), printmaking (007), an old-system sticker (008, an unknown barcode), food writing (009) and two scan files after a battery swap (010). The PR's last fix makes the verifier require exact CSV field values
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: 001, 004, 008 and 009 all ask for an 'exceptions sheet' in a short setup-then-request shape, and 008's sticker sentence points at the unknown barcode
- Your update:
