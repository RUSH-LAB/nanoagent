# [ ] schedule-change-reconciler

**Decision: Revise. The need is real (an organizer needs the final schedule, what was cancelled and what still clashes after a week of changes), but no one exports a CSV from a conference tool and writes the changes as a command list ("Swap rooms of S04 and S07."). Give the inputs as people have them, the program as published (a web page, PDF or pasted list) and the organizers' messages written naturally ("can we push Jae's pandas talk after lunch, Lakeview is taken"; "Amara is out sick, cancel her panel"), including later corrections, and let the agent work out the final schedule; the checker stays exact on the final rooms, times, cancellations and clashes**

Author: Wyatt Bellinger (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, conference scheduling

Difficulty: TBA
  - Reason: TBA

Skill summary: It applies a conference's posted schedule changes in order to the original session list, then reports the final sessions in universal time, the cancellations and any room or speaker clashes that remain

Background (non-technical general description): Conference organizers publish a schedule of sessions with rooms, speakers and times, and then post a stream of changes such as cancellations, moves and swaps as the event approaches. Organizers and attendees need the final schedule once all changes are applied, including any room or speaker double-booking that remains. Times are given with different time zone offsets

## [ ] Task prompt

- Example: The schedule for Thursday changed a lot this week. Attached is the export from our conference tool and the change log from the organizers' channel, in the order they were posted. Can you work out the final schedule, what's cancelled, and which clashes are still left?
- Natural or too structured: Too structured
  - Reason: No one exports a CSV from a conference tool and writes the changes as a command list

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the conference tool's CSV export and the organizers' fixed change wording
    - Why bundle: Any conference or event organizer can use it, and it can work together with other scheduling skills
- Unique and specific to the task prompt: No
  - Reason: It works for any export and change log in this format
- Reasonable: No
  - Reason: The need is real, but the inputs are a tool export and an invented command list instead of the published program and natural messages
- Why this specific skill: Cancel keeps details, corrections apply in place, times convert to UTC and clashes have a set definition
- Could other common skills do it: No
  - Reason: The change wording, the cancel and reinstate rules and the clash definition are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the final sessions, cancellations and clashes. The expected lines come from a replay (oracle.py) of the case's schedule.csv and changes.csv, and the line formats are in the skill
- Too vague, what it would miss: Not too vague; every session, cancelled and conflict line must match exactly
- Corner cases: The oracle raises an error on a change the skill does not call invalid, such as cancelling a session that is already cancelled or reinstating an active one, so such a log would crash the verifier instead of being scored

Feedback from human on verifiers:

TBA
