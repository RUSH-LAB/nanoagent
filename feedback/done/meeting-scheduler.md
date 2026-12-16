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
