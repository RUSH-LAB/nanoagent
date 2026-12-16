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
