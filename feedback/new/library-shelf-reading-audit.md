# [ ] library-shelf-reading-audit

**Decision (suggested by AI): done. The rules are all in the skill, every case's answer is computed by code from its own CSVs, and the ten cases each test a different rule; the data is small and several prompts name the case's one exception.**

Author: Wyatt Bellinger (wb20)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: data reconciliation, library inventory

Difficulty: Easy to medium
  - Reason: One short script over two CSVs of 5 to 9 rows that follows the skill step by step; the traps are a second copy of the same title (006), call numbers compared by decimal and volume value (641.5 = 641.50, v. 2 before v. 10 in 009), the status row before the order row (007), the order and duplicates continuing across two scan files (010), and non-Available copies kept out of the missing list (002, 010)

Skill summary: Compares a handheld shelf scan with the catalog export and writes a CSV of books to look for, scans that don't belong, status mismatches, repeat scans and breaks in call-number order

Background (non-technical general description): Libraries periodically walk a shelf with a barcode scanner (shelf reading) and compare what was scanned with what the catalog says should be there. Books the catalog lists as available but that were never scanned need to be searched for; scanned books that belong to another collection, are recorded as checked out, or aren't in the catalog at all need fixing at the desk; and books shelved out of call-number order need to be moved. Call numbers sort by Dewey number, then author, year, volume and copy. The exact rules and report layout are in the skill

## [ ] Task prompt

- Example: I had to swap batteries halfway down the field guide shelves and the scanner made another file when I restarted. Could you turn the two scans and the shelf list into one audit before I hand off to Priya? (010)
- Natural or too structured: Natural
  - Reason: Each reads like a librarian's note with the exports attached. Weak point: several name the case's one exception (005 "beeped twice", 006 "books that still aren't accounted for", 008 the old-system sticker, 003 and 009 the order), and 001, 004, 008 and 009 share the "exceptions sheet" wording

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any library doing inventory with a catalog export and scanner files can use it, and it can sit beside other circulation skills (e.g. library-fines)
- Unique and specific to the task prompt: No
  - Reason: It works for any shelf of Dewey nonfiction exported with these columns
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It fixes which scans count, how call numbers sort and the exact report layout, which a model would otherwise guess differently each time
- Could other common skills do it: No
  - Reason: A generic CSV or spreadsheet skill doesn't know the finding names, the call-number order or which statuses count as missing

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/shelf_audit.py computes the expected Shelf audit.csv from each case's own catalog and scan files (expected_report) and compares the agent's CSV row by row, field by field; it also checks the inputs are byte-identical. Every rule it applies is stated in the skill
- Too vague, what it would miss: Not too vague; every finding, title, file name, row number and previous barcode must match exactly, in order
- Corner cases: Equal call-number keys (641.5 HAN 2017 and 641.50 HAN 2017 c. 1 in 009) are accepted in either order, as the skill says. Fields are compared without trimming, so a stray space or a trailing blank line fails, which the skill's "exact" wording covers. A call number outside the regex would crash expected_report, but all ten cases parse. Otherwise none found

Feedback from human on verifiers:

## Updates from student PRs

### PR #100 (WyattBellinger, wb20): Wb20 task cases
- Merged: yes (new task, replacing the student's dropped citibike-nearby). ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/audit-library-shelves/SKILL.md, use-cases/001-010.json with files/ ('Catalog shelf list.csv' and 'Shelf scan 01.csv', in 010 also 'Shelf scan 02.csv'), verifiers/shelf_audit.py and verifier_001-010.py, each computing EXPECTED from the case's own files. A librarian compares a handheld shelf scan with the catalog export and saves 'Shelf audit.csv': unknown barcodes, wrong collection, status mismatches, duplicate scans, available copies missing from the scan, and breaks in call-number order (Dewey number, author mark, year, volume, copy). Cases on a cookbook shelf, seed library, textile arts, a history alcove, music, a returned display (006), printmaking (007), an old-system sticker (008, an unknown barcode), food writing (009) and two scan files after a battery swap (010). The PR's last fix makes the verifier require exact CSV field values
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: 001, 004, 008 and 009 all ask for an 'exceptions sheet' in a short setup-then-request shape, and 008's sticker sentence points at the unknown barcode
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 differ in substance, one main rule each: clean shelf (001, header only), missing vs checked-out/in-transit copies (002), out of order (003), wrong collection with an unscanned Travel book outside the missing check (004), duplicate scans (005), missing second copy of a scanned title (006), status mismatch plus out of order on the same row (007), unknown barcode plus out of order (008), decimal and volume-number sorting with equal keys (009), two scan files with a cross-file duplicate and an order break against the previous file (010). Data is realistic but invented (library-style 14-digit barcodes, plausible titles), 5-9 rows per file, and every case has at most two findings, so each case is easy on its own; no case is a template copy of another.
- New problems: none blocking. Weak points: the prompts of 003, 005, 006, 008 and 009 hint at the case's exception, and the uniformly tiny shelves keep difficulty low. ./run.sh check fails only on the expected 001-005 file-count line; all ten expected reports compute (Python 3.13 env).
- **Suggested decision: done** — move from new to done; the task meets the README rule (natural prompts, file-based data, code-computed verifier with every rule in the skill), with only optional polish on prompt hints and case size.
