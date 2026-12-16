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

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (calendar invites: ops check-ins in July 2027, daily physio reminders over the next week (007, relative dates), seedling reminders in April 2027, an inhaler filter reminder since 2025 in January 2027, a Spanish group in September 2027; verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged.
- Review points it touches:
  - Decision (drop for now: calendar apps already show the dates, only simple every-N-days rules): not addressed.
  - Verifier: new cases include an RRULE folded across lines (006) and an UNTIL earlier in the day than the occurrence (008).
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
