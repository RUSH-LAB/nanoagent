# [ ] archive-manifest-builder

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, file archiving

Difficulty: Medium
  - Reason: The work is a short script that turns the rules file's patterns into matches, walks the folder including hidden files, and hashes each file as raw bytes; it takes only a few steps, but the wildcard details, exclude-always-wins and sort order are easy to slip on

Skill summary: It goes through a project folder, picks the files that should be archived according to the project's rules, and lists each one with its size and a fingerprint that shows whether the file was later changed

Background (non-technical general description): A checksum manifest is a list of the files in a folder with a fingerprint (a SHA-256 hash) for each, so a recipient can confirm nothing was altered or corrupted when the files were sent. Researchers, software maintainers and archivists produce them when handing a project over for review or preservation, usually skipping files such as temporary or build leftovers

## [ ] Task prompt

- Example: I'm sending the tidewatch source to a reviewer at NOAA tomorrow. Can you make the checksum manifest for it? The project is in the tidewatch folder.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the project's own archive-rules format
    - Why bundle: This can work for anyone who needs to send a folder with a checksum manifest
- Unique and specific to the task prompt: No
  - Reason: This skill is not specific to a particular folder
- Reasonable: Yes
  - Reason: It is a real need: the receiver uses the manifest to check every file arrived intact
- Why this specific skill: The file list depends on the project's own archive-rules format
- Could other common skills do it: No
  - Reason: A generic checksum tool would hash the files but not pick them by these rules

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the manifest.csv the skill asks for. The expected rows are computed from the case's folder by rules.build_manifest after reading its archive-rules (manifest.py:14-25), so the picked files, sizes and hashes are not pasted. Header, columns and sort order follow the skill's Output format. It does not check that the reply states the file count or that the project folder is unchanged
- Too vague, what it would miss: Not too vague; it compares path, size and sha256 of every row exactly and the row count
- Corner cases: manifest.py:30 strips every cell and drops blank rows, so padding and blank lines are accepted. The expected text is not CSV quoted (manifest.py:24), so a file name containing a comma would be misread, but no case has one. Rows are compared by position, so a right manifest in another order is rejected, which the skill states

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #98 (raghavbollam, rrb6): Raghav Reddy Bollam (rrb6) - task submissions
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/006-010/ (a folder and its archive-rules each) and verifiers/verifier_006-010.py added, each calling the shared rules.build_manifest on the case's folder; verifiers/manifest.py: the header-mismatch reason now prints the header as comma-joined text instead of a Python list (no change to what is accepted); skill and cases 001-005 unchanged. 006 a handoff folder where nothing is cleared yet (header-only manifest); 007 a file name with square brackets ('Reel [12] side A.txt') next to other reels; 008 the same arrival.txt in several hall folders (same hash, different paths); 009 only the trail indexes across nested sector folders; 010 two readings.csv that look the same in a spreadsheet but differ in bytes (line endings)
- Review points it touches: Verifier, Corner cases: adds an empty manifest (006), brackets in a file name as literal characters (007), identical files at several paths (008) and byte-level differences such as line endings (010). Verifier, Reason: the header-mismatch reason text changed; the comparison itself is unchanged. Task prompt: five more prompts
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (in done/, no issue blocking) | Still holds: PR #98 only added cases 006-010 and a reason-text change in manifest.py. |
| Task prompt | Natural ("I'm sending the tidewatch source to a reviewer at NOAA tomorrow...") | Still natural: 007 "I'm returning the tape logs to the donor who lent us reel twelve. Both sides are logged now..." reads like a real request and names no rule. 006 ends "even on weeks when there's nothing to send", which hints the answer is empty. |
| Skills | SKILL.md: archive-rules glob syntax, exclude wins, bytes-level SHA-256, manifest.csv sorted by code point | Unchanged since 5e473e8e4 (36 lines). It states every rule the new cases test: literal characters other than `*`/`?`/`**` (007), `**/` matching no folder (009), reading as bytes (010), header-only manifest when nothing is picked (006). |
| Verifier | Computed by rules.build_manifest from the case's folder and archive-rules; exact path/size/sha256 per row | Unchanged in substance: verifier_006-010 each call `expected(case, project)` (manifest.py:14-25) on their own files/; only the header-mismatch reason text changed (manifest.py:43-44). No rule checked that the skill doesn't state. |
| Use cases | 001-005 | 001-010. New cases each target a different rule: 006 empty result (include under deposit/, all of it in excluded deposit/hold/), 007 `[12]` as literal text (fnmatch/glob would wrongly match Reel 1 and Reel 2), 008 `**/arrival.txt` also picks crew/arrival.txt while identical hall copies keep their own rows, 009 `parks/**/index.csv` with zero folders and not survey/parks/, 010 CRLF vs LF copies (text-mode reading gives the wrong hash). Data is tiny hand-written one-liner files (2-7 files per case, all under 100 bytes); 009 overlaps 003 (`**/` matching the top level). |
| Difficulty | Medium | Medium; 007 and 010 add real traps (glob bracket classes, newline translation), 006 is easy given the prompt's hint. |

- Open points from the staff review: reply's file count and project folder unchanged are still not checked (manifest.py:33-50 only reads manifest.csv), still open; expected text is not CSV quoted (manifest.py:24), still open but harmless: no file name in 001-010 contains a comma or quote (007's names have spaces and brackets only); padding/blank rows accepted (manifest.py:30), unchanged; position-based row order, unchanged and stated by the skill.
- New problems: 006's prompt nearly states the answer ("even on weeks when there's nothing to send"), so its exclude trap barely matters; 008's prompt asks to check "each hall's copy" while the rules also pick crew/arrival.txt, so a model following the prompt over the rules fails (the skill says the rules decide, so this is a fair test, but worth a staff look). No other real problems.
- **Suggested decision: done** — The new cases are computed by the same code, each tests a distinct rule the skill states, and no case is degenerate; 006's hinting prompt is a minor weakness, not a reason to move.
