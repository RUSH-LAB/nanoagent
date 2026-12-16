# [ ] rrule-expander

**Decision: Drop for now. Calendar apps already show every date of a repeating event once the invite is opened, and the skill covers only "every N days, N times or until a date", simple date arithmetic any model does without the skill. A harder, real version would connect to the person's own calendar app, but that needs access to their account, so it is left for later**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, calendar events

Skill summary: It lists the dates a repeating calendar event happens on within the days someone asks about, from the event's invite

Background (non-technical general description): Calendar invites in the standard .ics format can describe repeating events with a recurrence rule, known as an RRULE, instead of listing every date. Anyone who gets such an invite, such as a course attendee, may need to know which actual dates the event falls on. The rules are summarized in the skill.

## [ ] Task prompt

- Example: My pottery course invite is attached. I'm away until the {{+2m+7d|%o}} of {{+2m|%B}}, so which of the sessions can I still make between {{+2m+7d|%B %o}} and the end of the month?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a repeating calendar invite can use it, and it can work together with other calendar skills
- Unique and specific to the task prompt: No
  - Reason: It works for any daily invite and any days asked about
- Reasonable: No
  - Reason: A calendar app already shows these dates, and every N days is simple date arithmetic
- Why this specific skill: It says how COUNT, UNTIL and INTERVAL are counted and that the first and last day count whole
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the occurrences in the days asked. The expected list is computed by the student's expander (rrule_rules.py) from the invite's DTSTART and RRULE, with the dates the run uses, and the format is in the skill
- Too vague, what it would miss: Not too vague; it compares the whole list exactly, in order, or none
- Corner cases: None found; COUNT counted from DTSTART and an occurrence exactly at UNTIL are handled as the skill says

Feedback from human on verifiers:

TBA
