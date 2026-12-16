# [ ] sportsbrief-schedule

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

### PR #105 (haotianxia, hx50): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes (new task, replacing the student's dropped sportsbrief-changes). ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/ (tzdata), skill/scan-team-schedule/SKILL.md, use-cases/001-010.json with files/ (a team's downloadable .ics calendar), verifiers/schedule.py and verifier_001-010.py, each computing EXPECTED from the case's calendar. For a stretch of the calendar it reports the games, the back-to-backs, the longest road trip and the longest homestand, each game dated in the calendar's own time zone. Cases: 001 a typical month; 002 Friday-night and Saturday-afternoon games on one UTC date; 003 a postponed game (a cancelled entry and a new one at the end of the file); 004 a range across the new year; 005 a whole calendar with entries that are not games; 006 night games at both edges of a month; 007 home games in Honolulu; 008 a week with no game; 009 three games in three days; 010 road trips tied for longest
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: its input is the .ics calendar a team site offers, where the dropped sportsbrief-changes used a league event log; 001, 003, 006, 009 and 010 each list the skill's four outputs in the prompt; in 008 (a week with no game) only counting a non-game entry changes the answer
- Your update:
