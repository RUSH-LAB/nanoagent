# [ ] meeting-slot-finder

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, calendar availability

Difficulty: Medium
  - Reason: The agent has to read every calendar correctly (weekly repeats that started weeks earlier, cancelled events and events marked as free), keep the meeting inside working hours on one day, allow a meeting to start the minute another ends, and find the first slot across several days

Skill summary: Someone wants to meet with a few people and attaches each person's calendar exported from Google Calendar or similar; it finds the earliest time on the days asked, within working hours, when everyone is free for the whole meeting, counting meetings that repeat every week and ignoring cancelled ones and those marked as free; for example, the first two-and-a-half-hour block between 8am and 6pm from Monday to Wednesday when Marcus, Ingrid and Ravi are all free, or "No slot" if there is none

Background (non-technical general description): Finding a time when several busy people are all free is an everyday chore for assistants and calendar tools. People's calendars can be exported in the standard iCalendar (.ics) format, from which the earliest shared opening within working hours can be found

## [ ] Task prompt

- Example: I'm trying to get Marcus, Ingrid and Ravi in a room for a two and a half hour working session, some time from Monday December 21st through Wednesday the 23rd. Anything between 8 in the morning and 6 in the evening is fair game. I've exported all three of their Google calendars into the folder. What's the earliest block that works for everyone?
  - Note: The dates are filled in as a run on 11 December 2026 sees them; the use case writes them as placeholders that move with the run day
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with calendar exports can use it, and it works together with other scheduling skills
- Unique and specific to the task prompt: No
  - Reason: It works for any people, dates, working hours and meeting length
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It sets out how to read calendar exports (weekly repeats, cancelled and free events) and how back-to-back times count, which are easy to miss
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the earliest slot the prompt asks for. The expected line is computed from the case's .ics files by calendars.py and gaps.py, with the dates rendered for the run day, and the date and time form and No slot are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the exact date, start and end of the earliest slot, or No slot
- Corner cases: The line must match exactly, so 9:00 instead of 09:00 fails. Events with a TZID are read as local time without converting (as the skill says), and EXDATE is not read. Events over midnight or other repeat rules stop the verifier with an error

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #102 (pahchangarg, pp63): Pahchan Garg (pp63) - task submissions
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json (relative dates) with files/006-010/ (one .ics per person) and verifiers/verifier_006-010.py added, each calling the shared calendars.earliest; skill, solver and cases 001-005 unchanged. 006 Dana and Priya, one hour; 007 four people, two hours; 008 a three-hour workshop for three; 009 two and a half hours on either of two days, no slot; 010 three people on late shifts (noon to 8pm), three hours. The calendars hold weekly repeats, cancelled events and events shown as free
- Review points it touches: Verifier, Corner cases: adds a second 'No slot' case (009, after 005) and working hours that differ from the usual day (010). Task prompt: five more prompts
- Your update:
