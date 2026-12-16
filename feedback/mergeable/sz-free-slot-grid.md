# [ ] sz-free-slot-grid

**Decision: Mergeable into meeting-slot-finder, which is kept. Same job (find times that fit a meeting into free time without clashing with the calendar), here every start time on a fixed grid (every half hour, every 20 minutes) within one person's window, for a client call, a physio appointment, a band soundcheck or a lab instrument. The author gets credit**

Author: Shitian Zhao (zhaoshitian)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, meeting calendars

Difficulty: TBA
  - Reason: TBA

Skill summary: Someone who books appointments (a physio clinic, a client call, a band's soundcheck, a lab instrument) says when they are available, how long the appointment is, how often an appointment may start (every half hour, every 20 minutes) and what is already booked; it lists every start time they can offer, where the whole appointment fits before closing and overlaps nothing booked; for example, a physio free 1:10 to 5:30 with 20-minute start times, 40-minute appointments and three bookings can offer 2:10, 3:30 and 4:50

Background (non-technical general description): Scheduling meetings means finding times that fit inside someone's available window and do not clash with anything already on their calendar. Assistants, schedulers and booking tools do this routinely, typically offering start times on a regular grid such as every half hour

## [ ] Task prompt

- Example: Trying to find times to offer a client for a 45 minute call tomorrow. I'm working 9am to 5pm, and our booking page only offers start times on the hour and the half hour. Already in my calendar: standup 10 to 10:30, a design review that runs 10:15 to 11, a reminder at 12:30 that has no length, a workshop 2 to 3, a one-on-one from 3 to 3:30, and the school run 4 to 4:30. Which slots can I give them?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who books meetings or equipment can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any window, length, step and calendar
- Reasonable: Yes
  - Reason: People do look for open slots on a grid
- Why this specific skill: It states that the grid counts from the window's opening and that zero-length entries block nothing
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the open slots and the total. The expected slots are computed by a solver (slots.py expected) from the window, length, step and blocks typed in from the prompt. The format is in the skill
- Too vague, what it would miss: Not too vague; the list of slots and the total are compared exactly
- Corner cases: Hours without a leading zero and an en dash are normalized, so "9:00 - 9:45" is accepted though the skill asks for HH:MM-HH:MM. The blocks are typed in by hand in 24-hour time, so a misread of "2 to 3" would not show

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #105 (haotianxia, sz128): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: skill/find-free-slots/SKILL.md: a new paragraph on calendar-export CSVs (Subject, Start Date, Start Time, End Date, End Time, Show As): entries shown as Free are ignored, blank times mean midnight, overnight entries are clipped to the day. verifiers/slots.py: new calendar_answer. EXPECTED of 001-005 unchanged. Cases 006-010 added: two or three calendar exports combined, an overnight entry, an all-day entry, entries marked free, entries back to back, no open slot (010, 'Total: 0')
- Review points it touches: Skills: the skill now also reads CSV calendar exports, with the Free, blank-time and overnight rules. Verifier: the solver gains the export reader. Task prompt: five more prompts; their booking grids start at odd times ('from 8:10 … every 20 minutes', 'first possible start is 9:05 and the rest are every 25 minutes'); three cases have a single slot
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into meeting-slot-finder (same job: fit a meeting into free time around a calendar) | Still holds, more so: 006-010 now combine several people's calendar exports, ignore entries shown as free and clip to one date, which is what meeting-slot-finder's skill already does with `.ics` files (TRANSPARENT/CANCELLED ignored). |
| Task prompt | Natural | Natural: "Could you find a slot for the Northbank handover on February 18, 2027? The project lead and the training room both have to be free, so I've attached their calendars." Grids from odd openings ("every 25 minutes" from 9:05 in 008, "the badge desk only admits groups every 10 minutes from 8:35" in 010) are a little contrived. |
| Skills | General; grid counts from the window's opening, zero-length entries block nothing | Same rules plus a paragraph on CSV exports: Free ignored; Busy, Tentative, Out of Office block; blank times mean midnight; overnight events clipped to the date. |
| Verifier | Solver on window, length, step and blocks typed in from the prompt | 006-010: `calendar_answer` (`verifiers/slots.py:47`) reads the blocks from the case's own CSVs; only date, window, length and step are typed in from the prompt. No rule beyond the skill. |
| Use cases | 001-005 | 001-010. 006-010 share one template: same six-column CSV, and each case has one Free entry, one zero-length Busy entry, a Tentative and an Out of Office entry, entries back to back; answers are tiny (one slot in 006, 007, 009; two in 008; none in 010). |
| Difficulty | TBA | Easy to medium: a minute-level scan over at most a few dozen entries; the new cases add only CSV reading. |

- Open points from the staff review: blocks typed in by hand: fixed for 006-010 (read from CSV by `calendar_answer`), unchanged for 001-005. Lenient slot normalization (`normal`, `slots.py:79`): still there, harmless.
- New problems: the skill's new all-day and overnight rules change no answer. Recomputing 006-010 with multi-day entries ignored gives the same expected answer in every case: 007's overnight stacks fall outside the window or under other entries, and 008's and 010's all-day entries end at 00:00 on the day or are Free. Those rules are ×0 traps. Treating Free as busy changes nothing in 009 or 010, and ignoring Tentative or Out of Office changes nothing in 007. 010 (`Total: 0`) depends only on Tentative and Free.
- **Suggested decision: mergeable** — The task is still the meeting-slot-finder job with a start-time grid, and the PR's calendar-export cases make it closer to that task; the new cases are also templated and leave the overnight/all-day rules untested.
