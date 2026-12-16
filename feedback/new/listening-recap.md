# [ ] listening-recap

**Decision (suggested by AI): revise-needed. The skill, data and verifier are sound and computed by code, but cases 006-010 repeat the setups of 001-005 (same periods, same kind of trap) and none of them tests the private-session or same-song-different-id rules, which only one case each exercises.**

Author: Runhua Liu (XcutingUnicorn235, rl218)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: data analysis, personal music statistics

Difficulty: Easy to medium
  - Reason: The work is one short script over one to three JSON files; the traps are the period filter in UTC across several files, dropping podcasts, audiobooks and private sessions, the 30-second play threshold (not Spotify's own `skipped` flag, which is true on some plays of 30 s or more), merging one song's several ids, and ties broken by listening time

Skill summary: From someone's Spotify extended streaming history export, it works out a recap for a period they name: total minutes, the top 5 artists by listening time and the top 5 songs by plays

Background (non-technical general description): Spotify lets anyone download their full listening history, a list of every stream with when it ended and how long it played. People use it to make their own "Wrapped" for any period, or to check the official one. Doing it right takes care: podcasts and audiobooks are in the same files, private sessions should be left out, a song can appear under two ids, and a short stream is a skip rather than a play. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: Spotify Wrapped came out and honestly it feels off, like it stopped counting sometime in the fall. I requested my full data export, it's attached. Can you work out my real 2025, total minutes plus my top 5 artists and top 5 songs?
- Natural or too structured: Natural
  - Reason: Each prompt is a short message in a person's own voice with the export attached as Spotify names it; none restates a rule from the skill

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a Spotify export can use it for any period, and it can work with other personal-data skills
- Unique and specific to the task prompt: No
  - Reason: It covers any period and any listener's export, not one case
- Reasonable: Yes
  - Reason: The rules (UTC day of `ts`, music only, no private sessions, song = title + artist, play = at least 30 s, minutes floored, stated tie-breaks) are what a careful person would decide and are all written down
- Why this specific skill: It fixes the choices an export leaves open (what is a play, what counts, how to break ties), so a recap has one right answer
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: EXPECTED is computed by recap.py from the case's own Streaming_History_Audio files in use-cases/files/, with only the period's first and last day typed in each verifier from the prompt; the answer lines must equal it line for line. It checks no rule the skill doesn't state
- Too vague, what it would miss: Not too vague; every line is compared exactly, including minutes and play counts
- Corner cases: Ties by name are Python's code-point order, which the skill states ("character by character"). Artists are ranked by exact milliseconds, not by floored minutes (case 009: Claude Debussy and The National are both 49 min), as the skill says "most listening time"; floored-minute ranking with the A to Z tie-break gives the same order there. Otherwise none found

Feedback from human on verifiers:


## Updates from student PRs

### PR #60 (XcutingUnicorn235, rl218): rl218 tasks: fix schema-mapper and meeting-scheduler, add listening-recap, timesheet-invoice, run-splits
- Merged: yes
- What changed: new task. SKILL.md (a recap for a period from Spotify's extended streaming history: total minutes, top 5 artists by minutes, top 5 songs by plays; UTC dates, music only (no podcasts or audiobooks), incognito plays excluded, a song is title + artist not URI, a play is at least 30 s, minutes floored, stated tie-breaks); env/ with no dependencies; 10 cases, each with one to three Streaming_History_Audio_*.json files (a full year, a classical listener, 2024, April-June, June-August with audiobooks, October-November); solver verifiers/recap.py and verifier_001-010.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, all with realistic but generated exports (made-up track ids, ip addresses in the 203.0.113.x documentation range, one device per file) holding real artists and songs. What each tests: 001 full 2025 from two files with late-2024 streams to drop and a play tie broken by time (Good Luck, Babe! vs Anti-Hero, 100 plays); 002 March with 46 podcast streams; 003 2024 from three files with 9 private-session streams, the only case with any; 004 June-August with 3 songs under two ids each, the only case with any; 005 a road-trip week with mostly podcasts and one song; 006 a classical listener, every stream in period and nothing to filter but skips (accented names); 007 2024 from three files, many skips and 100 plays flagged `skipped` though over 30 s; 008 April-June with a play tie broken by time; 009 June-August with 132 audiobook/podcast streams; 010 October-November with a three-way tie at 9 plays. 006-010 add no new rule: 007 repeats 003's period and file layout (`use-cases/007.json`, `003.json`), 009 repeats 004's period and 002's non-music filter, 008 and 010 repeat 004's sub-period filter, and 006 is the weakest (nothing in the file is out of period, non-music or private).
- New problems: none of 006-010 has a private-session stream or a song under two ids, so those two rules rest on one case each (003, 004). `./run.sh check task=listening-recap` reports only the expected 001-005 count line, and all ten verifiers compute EXPECTED.
- **Suggested decision: revise-needed** — The task is sound, but the new cases should differ in substance: give some of 006-010 the private sessions and several-id songs that only 003 and 004 test, and change 007's or 009's period so it does not repeat an earlier case.
