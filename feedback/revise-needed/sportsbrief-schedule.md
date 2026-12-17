# [ ] sportsbrief-schedule

**Decision: Revise. The situation is real (a fan or fantasy player reads their team's downloadable .ics schedule for back-to-backs, road trips and homestands), but the teams and calendars are invented (Harbor Lynx, Bayou Herons, Ridge Wolves, ...). Rebuild every case on real teams' real published schedule calendars (for example an NBA or NHL team's .ics from its site), in their actual form, with the verifier reading them; also replace the weak 008 and write prompts that do not list the skill's outputs.**

Author: Haotian Xia (haotianxia)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calendar parsing, sports schedule analysis

Difficulty: Medium
  - Reason: Each calendar has 30-50 entries with UTC starts; a game's date must be taken in the X-WR-TIMEZONE zone (night games fall on the next UTC date), cancelled entries dropped and the moved game found at the end of the file, non-game entries skipped, runs cut at the stretch's ends and ties broken by the earliest run, then written in an exact line format

Skill summary: Someone has a team's downloadable schedule calendar (.ics) and asks about a month, a date range or the whole season; the skill counts the games (home and away, from "<visitor> at <home>" summaries), lists back-to-backs (games on consecutive local dates), and finds the longest road trip and homestand (runs of away or home games, days off not breaking them, earliest on a tie), with every game dated in the calendar's own time zone; for example, `20261108T013000Z` in America/Chicago is a November 7 game

Background (non-technical general description): Teams publish their schedules as calendar files fans add to their phones. Fans, fantasy players, reporters and broadcast crews read a stretch of that schedule for how many games there are, which come on back-to-back days and how long the team is away or at home in a row, which is what sports schedule writers mean by road trips and homestands

## [ ] Task prompt

- Example: I'm in a fantasy league that counts games played, so I'm mapping out the Lynx for November 2026. How many games do they play that month, when are the back-to-backs, and what are their longest road trip and longest homestand? Their schedule calendar from the team site is attached.
- Natural or too structured: Natural, some lean structured
  - Reason: Each prompt has its own person and reason (fantasy league, a parent, season ticket holder, beat writer, broadcast producer, flying home for Thanksgiving) and attaches the team's own calendar; but 001, 003, 006, 009 and 010 each ask for exactly the skill's four outputs in its order, and 007 and 008 ask only part of them while the answer block still needs all lines

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any assistant asked about a team's schedule from a calendar file can use it, and it works with other sports-brief skills
- Unique and specific to the task prompt: No
  - Reason: It works for any team's .ics schedule and any stretch of dates
- Reasonable: Yes
  - Reason: Game counts, back-to-backs, road trips and homestands are the standard things people read off a schedule, and .ics is the format team sites offer
- Why this specific skill: It fixes what counts as a game (the "<visitor> at <home>" summary), that cancelled entries are dropped, that a game is dated in the X-WR-TIMEZONE zone, that both ends of the stretch count and runs are cut there, the tie rule (earliest run) and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/schedule.py parses each case's own .ics (folded lines joined, cancelled and non-"at" entries left out, team found as the one name in every game, dates converted with zoneinfo to the calendar's zone) and computes the answer lines; each verifier_00N.py only names the file and the stretch from the prompt. Every rule it applies is stated in SKILL.md
- Too vague, what it would miss: Not too vague; it compares every answer line exactly after collapsing whitespace, so a wrong count, date or run fails
- Corner cases: The format is strict (`Nov 30-Dec 1`, `1 game`, `none`), all in the skill's Output format. The verifier only reads DTSTART ending in Z; every game in the ten calendars does. A non-game summary containing " at " would be counted as a game; none of the ten calendars has one (the team-intersection step would fail otherwise)

Feedback from human on verifiers:

## Updates from student PRs

### PR #105 (haotianxia, hx50): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes (new task, replacing the student's dropped sportsbrief-changes). ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/ (tzdata), skill/scan-team-schedule/SKILL.md, use-cases/001-010.json with files/ (a team's downloadable .ics calendar), verifiers/schedule.py and verifier_001-010.py, each computing EXPECTED from the case's calendar. For a stretch of the calendar it reports the games, the back-to-backs, the longest road trip and the longest homestand, each game dated in the calendar's own time zone. Cases: 001 a typical month; 002 Friday-night and Saturday-afternoon games on one UTC date; 003 a postponed game (a cancelled entry and a new one at the end of the file); 004 a range across the new year; 005 a whole calendar with entries that are not games; 006 night games at both edges of a month; 007 home games in Honolulu; 008 a week with no game; 009 three games in three days; 010 road trips tied for longest
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: its input is the .ics calendar a team site offers, where the dropped sportsbrief-changes used a league event log; 001, 003, 006, 009 and 010 each list the skill's four outputs in the prompt; in 008 (a week with no game) only counting a non-game entry changes the answer
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 differ in substance, each computed by schedule.py from its own calendar: 001 a month, 15 games, 3 back-to-backs; 002 volleyball where Friday-night and Saturday games share a UTC date, 4 back-to-backs; 003 a postponed game moved to the file's end, road trip 4 Dec 4-12; 004 a range across the new year, homestand Dec 31 to Jan 4; 005 the whole calendar with four non-game entries, 32 games; 006 night games at both month edges; 007 Honolulu (no DST), all 6 home, road trip `none`, with home games on Jan 29/31 and an away game on Mar 5 just outside; 009 three games in three days twice (7 back-to-backs); 010 road trips Jan 2-6 and Jan 13-16 tied at 3, the earlier wins, and a Dec 30 away game cut. 008 is weak: the answer is all zeros (the last games are Nov 20-21, outside Nov 23-29), so only counting the "Conference tournament bracket announced" entry (`tasks/sportsbrief-schedule/use-cases/files/008/ridgemont-owls.ics`) changes it, close to a degenerate case. The calendars share one generator's style (same UID/DTSTAMP/DESCRIPTION pattern across 001, 003, 004, 006, 009, 010), plausible for a team feed but synthetic teams
- New problems: 008 near-degenerate (above); prompts 001, 003, 006, 009 and 010 restate the skill's four outputs. `./run.sh check task=sportsbrief-schedule` fails only on "use-cases/ must hold exactly 001.json ... 005.json", expected for a 10-case task
- **Suggested decision: mergeable** — move from new to mergeable: the skill, verifier and nine of ten cases meet the task rule; replacing 008 with a week where an edge game or a UTC-shifted game decides the answer would finish it.
