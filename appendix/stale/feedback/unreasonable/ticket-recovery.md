# [ ] ticket-recovery

**Decision: Drop. Point-in-time recovery of a ticket database (verify snapshot checksums, replay an overlapping transaction journal, block on missing or conflicting commits) is a database administrator's job done in code, on invented backups and journals; not an everyday request.**

Author: Jacob Lieb (jwlieb, jwl10)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data recovery, help-desk ticket queue

Difficulty: Medium
  - Reason: Each bundle is small (one to three tickets, two to five journal rows), but the agent must verify checksums, pick the right snapshot (not the newest, not one past the cutoff), merge overlapping journal files, tell pending, duplicate and conflicting rows apart, and write a manifest whose every field is exact

Skill summary: Rebuilds a ticket queue as it stood at a given commit from a backup bundle (snapshot exports with checksums plus journal files of later changes), or says exactly why it cannot (no verified snapshot, a missing commit or a conflicting commit), and leaves a manifest of how it was done

Background (non-technical general description): Help-desk and support teams keep their tickets in a queue that is backed up as periodic full exports (snapshots) plus a running log of every change (the journal). When something goes wrong, such as a bad import, staff restore the queue to a known point: they start from the last good snapshot before that point and replay the logged changes up to it. Backups can be damaged or incomplete and log copies from two mirrors can overlap or disagree, so a careful restore checks the files first and stops, with a reason, when the history has a gap or a contradiction. The exact rules are in the skill

## [ ] Task prompt

- Example: The ticket import went wrong after commit 104. Can you use the attached backups and journal exports to restore the support queue through that commit and leave the recovery manifest for the incident record?
- Natural or too structured: Natural
  - Reason: Short incident requests in an on-call engineer's words; each names the queue, the cutoff commit and the attached bundle, with no restated rules. Some lean on the skill's terms ("manifest", "sequence"), which an engineer on such a team would use

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: The bundle layout (backup_catalog.csv with sha256, journal JSONL with committed/pending rows) and the manifest's keys and reason codes are this team's own conventions
    - Why bundle: N/A
- Unique and specific to the task prompt: Yes
  - Reason: It only restores ticket queues from this bundle format
- Reasonable: Yes
  - Reason: Snapshot plus log replay with integrity checks is how point-in-time restores work, and refusing to restore past a gap or a disagreement is what a careful operator does
- Why this specific skill: It fixes the choices a restore leaves open: inclusive cutoff, highest verified snapshot at or before it, alphabetical tie-break, overlapping duplicates count once only if the change lists match in order, stop at the first problem in sequence order, upsert replaces the whole row, and the exact manifest and CSV
- Could other common skills do it: No
  - Reason: A general data or CSV skill would not know the reason codes, the tie-break or when to refuse

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: recovery.py computes EXPECTED from the case's own catalog, snapshots and journals in use-cases/files/ and the cutoff parsed from the prompt, then checks every manifest key (value and JSON type), the restored CSV row by row, and that no CSV exists when blocked. Every rule it applies is in the skill
- Too vague, what it would miss: Not too vague; the manifest must match key for key and the CSV row for row, header included
- Corner cases: The type check rejects 104.0 for 104, which the skill's "JSON numbers" allows only loosely. A blank assignee must stay blank in the CSV; writing "unassigned" fails, and the skill says a blank means unassigned without saying how to write it back. The cutoff is read from the prompt by a regex on "sequence N" or "commit N", which every prompt matches once

Feedback from human on verifiers:


## Updates from student PRs

### PR #67 (jwlieb, jwl10): Add five benchmark tasks for jwl10
- Merged: yes
- What changed: new task. Skill recover-ticket-state (restore a ticket queue to a requested commit from a backup catalog, snapshot exports and overlapping journal archives, or say why recovery is blocked: no verified snapshot, a missing or a conflicting commit); env/ with no dependencies; 10 cases, each with backup_catalog.csv, snapshots/*.csv and journal/*.jsonl; the answer is a saved tickets_restored.csv and recovery_manifest.json; solver verifiers/recovery.py. Per the PR's Codex pilot: 6.7 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, all hand-written with distinct queues, ticket IDs and names. 001 skips a snapshot past the cutoff and merges an agreeing overlap; 002 falls back past a snapshot whose checksum fails; 003 a missing commit (552); 004 two mirrors disagree at 7602; 005 the cutoff commit is only pending; 006 a snapshot exactly at the cutoff (0 replays) with a conflict before it that must be ignored; 007 a commit-0 empty snapshot, out-of-order rows and an empty result (header only); 008 no verified snapshot (one checksum wrong, one file missing, one past the cutoff); 009 two identical snapshots at 610, alphabetical tie-break; 010 pending rows ignored and a delete-upsert-delete within one transaction plus a blank assignee. 006-010 test rules 001-005 do not. Weak spot: every bundle is tiny (at most three tickets), so the work is reading rules, not data; 009's tie-break only changes the manifest's snapshot_path, since both files are byte-identical.
- New problems: none. `./run.sh check task=ticket-recovery` prints only the expected "must hold exactly 001.json ... 005.json" line; all ten verifiers compute EXPECTED (5 restored, 1 restored-empty, 4 blocked).
- **Suggested decision: done** — Natural prompts, a skill that states every rule the code checks, and ten cases that each exercise a different recovery rule; the toy-sized data is the only weakness.
