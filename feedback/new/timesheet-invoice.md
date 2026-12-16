# [ ] timesheet-invoice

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
- What changed: new task. SKILL.md (per-client invoice totals from Toggl Track detailed-report CSVs: each entry rounded up to 6 minutes, entries tagged no-charge left out, every user's time, a project rate overrides the client rate, an entry dated by its start, each client's total rounded half up to the cent; one or several files); env/ with no dependencies; 10 cases with Toggl_time_entries_*.csv files (one month, a team export, project rates, a three-week period across two monthly files, a week); solver verifiers/bill.py and verifier_001-010.
- Review points it touches: every field is empty (new task).
- Your update:
