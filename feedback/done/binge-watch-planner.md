# [ ] binge-watch-planner

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, TV watching

Difficulty: Medium
  - Reason: The work is stepping through the free-time slots by hand, fitting each episode whole into a slot and stopping a show when it would end after it leaves; a short script or careful hand count does it, but the order of the leaving check, the slot edges and midnight days are easy to get wrong

Skill summary: Given the shows someone wants to watch, in order, and their free time this week, it works out which episodes they will watch each day, and which shows they will finish or miss

Background (non-technical general description): People often have a list of shows to catch up on but only a few free evenings, and a show may be removed from the streaming service on a certain day. Episodes have different lengths, and an episode only gets watched if it fits whole into a free block of time. So it is not obvious how far they will get, and whether they will finish a show before it disappears. The exact planning rules are summarized in the skill

## [ ] Task prompt

- Example: Can you plan my TV for this week? I want to get through Glass Harbour first, then The Ninth Kitchen, then Saltmarsh. Glass Harbour has episodes 7 to 10 left, 45, 60, 50 and 40 minutes long, and it leaves the service on Tuesday at 9pm. The Ninth Kitchen is three episodes of 30, 30 and 60 minutes, and Saltmarsh is two, 25 and 50 minutes. I'm free Monday from 7 to 7:45pm and again from 8 to 9pm, Tuesday 8 to 9pm at my sister's and then 9 to 10pm once I'm home, Wednesday night from 11pm until 12:40am, Friday 7 to 8pm and Saturday 10 to 11am. What do I end up watching each day?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who watches shows in their free time can use it, and it can work together with calendar or planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any watch list and set of free slots
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It turns a watch list and a week of free time into a day-by-day plan, and says which shows get finished
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the plan for each day and how each show ends up. The expected answer is computed by a simulation in rules.py from the shows and free time as each verifier writes them out from the prompt. Every rule and the line format are in the skill
- Too vague, what it would miss: Not too vague; it compares all seven day lines and every show line exactly
- Corner cases: Slots that cross midnight (case 001 Wednesday, case 004 Friday) test the new-day rule, and the code handles them as the skill says. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #58 (chloep23, NetID not given in the PR; Chloe Park): Chloe Park: added library-fines task and cases 006–010 for four existing tasks
- Merged: yes
- What changed: free time now comes from the person's calendar export (calendar.ics) and the watching hours they state, not from slots typed in the prompt. SKILL.md gains a Free time section (watching hours past midnight belong to the evening they start; timed events are busy, overlapping events merge; all-day, TRANSP:TRANSPARENT and STATUS:CANCELLED events are not busy; only next week, the Monday to Sunday after today, counts; folded lines are joined) and drops "slots never merge, even when one ends exactly when the next begins". Cases 001-005 rewritten with calendar.ics files and relative dates; new verifiers/calendar_slots.py; cases 006-010 added. Check passes on 10 cases and 366 run dates.
- Review points it touches:
  - Decision (done, released): the released task's skill, prompts and verifiers change.
  - Task prompt: the person now gives watching hours and attaches a calendar instead of listing free slots.
  - Skills: new free-time rules from the calendar; the rule that adjacent slots never merge is removed.
  - Verifier: slots computed from calendar.ics by calendar_slots.py; cases are relative to the run date.
  - Difficulty (medium; the PR measured 1.1 mean tool calls before): PR's Codex pilot over 4 mean tool calls after the change (4.2-6.9 range given).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (Medium, scheduling; natural prompt, verifier computed by rules.py) | Mostly holds, but case 008 is degenerate (see New problems) |
| Task prompt | Natural: free slots typed out in the prompt ("I'm free Monday from 7 to 7:45pm and again from 8 to 9pm, ...") | Natural and less structured: the person gives watching hours and attaches calendar.ics, e.g. 009 "Ashfall is leaving next Wednesday at 10pm and I still have episodes 5, 6 and 7 ... I watch between 8 and 10:30 every evening but my calendar's pretty packed, I've attached it." |
| Skills | Order, whole-episode fit, leaving check before slot check, midnight day rule, finished/left/out of time, line format; "slots never merge" | Adds a Free time section (hours past midnight belong to the evening they start; timed events busy, overlaps merge; all-day, TRANSP:TRANSPARENT, STATUS:CANCELLED not busy; only next Monday-Sunday; unfold lines); drops the no-merge rule. Planning rules unchanged |
| Verifier | Expected lines simulated by rules.py/week.py from slots the verifier writes out from the prompt | Still computed by code from the case's own files: calendar_slots.py reads the rendered calendar.ics and subtracts busy events from the prompt's hours (calendar_slots.py:53-88), then week.expected plans. Each rule it applies (transparent, cancelled, all-day, next-week window) is in the skill. No RRULE/EXDATE in any calendar, so the parser not expanding recurrences is not exercised |
| Use cases | 001-005 | 001-010 with Google-Calendar-style exports (4-13 events, decoys outside next week, transparent/all-day events). 006-010 differ in substance: 006 a transparent "maybe call Jess?" splits nothing (counting it busy changes Friday); 007 Friday slot to 02:00, Harbour Lights `left` without being reached; 009 leaving check on Ashfall 7; 010 night shifts leave a Friday 21:50-00:30 slot across midnight. Weak: 008 (below) |
| Difficulty | Medium | Medium, a bit harder: the agent must now parse the .ics and subtract busy time before the same simulation (PR's Codex pilot: 1.1 → over 4 mean tool calls) |

- Open points from the staff review: the review raised no issues. Its corner cases moved: the Wednesday 11pm-12:40am slot of old 001 is gone (001 now has no midnight slot); midnight is still tested by 004 (Friday 23:35-Saturday 01:00, Deep Shelf finished Saturday 00:25), 007 and 010. The "slots never merge" rule is removed from the skill, consistent with slots now being calendar gaps.
- New problems:
  - Case 008 is degenerate: every watching slot is 45 minutes (weekday 7:50-8:35am, verifier_008.py HOURS) and Iron Coast's pilot is 65 minutes, so nothing is ever watched whatever the calendar says; the expected answer is seven `none` lines and both shows `out of time` (computed for run dates 2026-12-16 and 2027-03-10). No calendar mistake changes it. Its prompt's "unless I'm not commuting that day" also hints that the all-day "Team day" event (files/008/calendar.ics) frees the morning, while the skill says all-day events are not busy; that ambiguity is hidden only because the answer cannot change.
  - Only the description lines in 001 and 003 are folded, so the skill's unfolding rule never affects an answer (minor).
  - `./run.sh check task=binge-watch-planner` stops at the 001-005 count rule only (expected for 10-case tasks).
- **Suggested decision: revise-needed** — move from done to revise-needed for one fix: replace case 008 with one where the calendar and the leaving/fit rules change the answer. The skill, the code-computed verifier and the other nine cases are sound.
