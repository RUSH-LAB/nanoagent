# [ ] meeting-scheduler

Author: Runhua Liu (XcutingUnicorn235)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, meeting rooms

Difficulty: Hard
  - Reason: In every case one meeting cannot fit, and booking each meeting in turn at its first free slot often fits fewer than possible, so the agent has to search the combinations of days, times and rooms against seven people's calendars, the room sizes and the fixed days

Skill summary: Someone booking a team's week lists the meetings people asked for (who attends, how long, how many seats, and sometimes a fixed day), the meeting rooms and their sizes, and attaches everyone's calendar export; it picks a day, a time and a room for each meeting so that nobody is double-booked and every room is big enough, fitting in as many meetings as possible, and saves the schedule as a spreadsheet; for example, the product team asked for 8 meetings and at most 7 can fit

Background (non-technical general description): Offices have to fit many meetings into a week while respecting everyone's calendar and the size and availability of meeting rooms. Assistants and calendar tools handle this, using people's calendars exported in the standard iCalendar (.ics) format

## [ ] Task prompt

- Example: I'm trying to lock in next week for the product team and I doubt everything fits. Everyone's calendar export is attached. We have three rooms: the Fishbowl seats 4, Atlas 6 and the Big Room 10. Here's what people have asked for. First, sprint planning, an hour with Priya, Marta, Kenji and Rachel, so room for 4. Design review is 2 hours with Marta, Rachel and Hannah, and it needs 6 seats because we put it on the big screen. Budget check-in is Marta and Rachel for an hour, 3 seats, and finance wants it on Friday. Hiring sync for Luis and Hannah and Vendor call for Rachel and Luis are an hour each, 3 seats each. Roadmap is Priya and Rachel for 2 hours on Monday, 3 seats. Retro is Tom, Marta, Kenji and Luis for an hour, 5 seats. And Onboarding, Kenji, Rachel and Luis, 2 hours, 3 seats, also on Monday. Fit in as many as you can and save it as schedule.csv.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any team that books rooms and people can use it, and it works together with calendar skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of meetings, rooms and calendars
- Reasonable: Yes
  - Reason: Fitting a week of meetings into rooms and calendars is a real chore
- Why this specific skill: It fixes the working day (whole-hour starts from 9:00, ending by 17:00) and warns that booking in turn fits fewer meetings than a full search
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the schedule.csv the prompt asks for. It accepts any schedule that keeps every rule (rules.py) and holds as many meetings as the exact search in solve.py finds, and the header and columns are in the skill's Output format
- Too vague, what it would miss: Not too vague; a schedule that breaks any rule or holds fewer meetings than the optimum is rejected
- Corner cases: In every case the most that fit is one fewer than asked for (7 of 8, 8 of 9). The calendars are for the week of 7 to 11 December 2026 although some prompts say "next week"; the answer only names weekdays, so this does not change it. Times like 09:00 or 9:00 are both accepted although the skill shows 14:00. Titles, days and room names are case-sensitive. Events are read only from the day of DTSTART with whole-hour DTEND (schedule.py:30), so an event with minutes or over midnight would be misread

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #60 (XcutingUnicorn235, rl218): rl218 tasks: fix schema-mapper and meeting-scheduler, add listening-recap, timesheet-invoice, run-splits
- Merged: yes
- What changed: verifiers/schedule.py read_busy: an event now blocks every whole hour it touches (an event ending at 12:30 blocks 12:00-13:00); before, an event ending at half past freed that hour. rules.py, schedule.py and verifier_001-005 otherwise only reformatted (long lines joined). Cases 006-010 added (a design studio, a food bank whose Town hall needs 14 seats though the largest room holds 10, a dental practice, a lab with lengths left to the default hour and one seat per person, a team whose new member has an empty calendar and a three-hour workshop). SKILL.md, env/ and cases 001-005's prompts and files unchanged; EXPECTED of 001-005 is the same as before the PR.
- Review points it touches: Verifier, Corner cases: the review notes events are read only with whole-hour DTEND (schedule.py:30) and an event with minutes would be misread; an end with minutes now blocks the hour it ends in (an event that starts with minutes or crosses midnight is still read by its start hour and day). Verifier, Corner cases: the review's "in every case the most that fit is one fewer than asked" no longer holds for every case: in 006 (6 of 6) and 010 (7 of 7) every meeting fits; in 007 (5 of 6, its Town hall needs 14 seats and the largest room holds 10), 008 (5 of 6) and 009 (7 of 8) one does not. Task prompt: five more prompts (006-010).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds; the verifier fix is right, but four of the five new cases are much easier than 001-005 (see Use cases). |
| Task prompt | Natural (001: the product team, 8 meetings, three rooms) | Natural. 006 opens "Can you sort out next week for the studio? Calendars for all five of us are attached." 009 says "Anything without a length is an hour, and each meeting needs one seat per person in it", which reads like a real person's shorthand. |
| Skills | Bundle; whole-hour starts 9:00-17:00, and a warning that first-come booking fits fewer meetings | Unchanged (SKILL.md is not in the diff). An event "blocks that person from its DTSTART to its DTEND", and the attendee rule "free for every hour" makes a 12:30 end block 12:00-13:00, which matches the new read_busy. |
| Verifier | Code: rules.py checks the rules, and solve.py's exact search gives the maximum | Still code that reads each case's own .ics files (schedule.py:20-30). An event now blocks every whole hour it touches (schedule.py:28); the skill's rules already imply this, so it adds no rule the skill doesn't state. |
| Use cases | 001-005 | 001-010. 006-010 use different organizations, names and rooms, with Outlook/Google PRODIDs and :30 ends, and they test different things: 007 has a meeting too big for every room, 009 has default lengths and seats, and 010 has an empty calendar and a 3-hour meeting. Weak: 006-009 need no search (see New problems). |
| Difficulty | Hard: first-come booking fits fewer meetings than possible | Hard for 001-003 and 010 only. In 004-009, booking in prompt order at the first free slot already reaches the maximum. |

- Open points from the staff review:
  - Events read only with a whole-hour DTEND (old schedule.py:30): **fixed.** An end with minutes now blocks its hour (schedule.py:28). 008 and 010 have :30 starts and ends (e.g. 008/brennan.ics:13 `DTSTART:20261208T143000`). No event crosses midnight, so reading by start day is still correct for every case.
  - "In every case the most that fit is one fewer than asked": **no longer true.** 006 (6 of 6) and 010 (7 of 7) fit every meeting.
  - Calendars dated 7-11 Dec 2026 while prompts say "next week": still the same; the answer names only weekdays.
  - Time format, case-sensitive titles, days and rooms: unchanged (schedule.py:17, 64-65, 87).
  - Feedback from human on verifiers: still TBA.
- New problems:
  - I ran a first-come pass (meetings in prompt order, each at the first open day, hour and room that breaks no rule). It holds the maximum in 006 (6), 007 (5), 008 (5) and 009 (7). In 007-009 the missing meeting can never be placed: 007's Town hall needs 14 seats and the largest room has 10; 008's Supplier meeting has no hour on Thursday when Paloma and Brennan are both free; 009's Group meeting has no hour when all five are free. So these four cases never test the skill's main point, that booking in turn fits fewer meetings than a full search. Only 010 does: first-come gets 6 and the maximum is 7. Each case still has a plausible trap (for example, putting the Town hall in the Community Room anyway, or missing 009's default lengths and seats).
  - `./run.sh check task=meeting-scheduler` fails only on the expected 001-005 rule ("use-cases/ must hold exactly 001.json ... 005.json").
- **Suggested decision: done** — The verifier fix is correct, and the new cases are realistic and checked by code. I suggest asking the author to make 006-009 need search (as 001-003 and 010 do), not to change the category.
