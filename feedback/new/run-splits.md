# [ ] run-splits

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

### PR #60 (XcutingUnicorn235, rl218): rl218 tasks: fix schema-mapper and meeting-scheduler, add listening-recap, timesheet-invoice, run-splits
- Merged: yes
- What changed: new task. SKILL.md (km or mile splits from GPX: haversine with R = 6371 km, pauses between track segments and between files excluded, split boundaries interpolated in time, a partial last split, the fastest whole split); env/ with no dependencies; 10 cases with .gpx files (two files from a watch and a phone, the Chicago Marathon, a run saved as two activities, mile splits for a tempo run, a short night run); solver verifiers/splits.py and verifier_001-010, which allow 1 s and 0.01 units in canonical form.
- Review points it touches: every field is empty (new task).
- Your update:
