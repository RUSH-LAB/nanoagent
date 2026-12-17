# [ ] timesheet-invoice

**Decision: Drop. Too easy and confusing as a request: once the skill spells out the rules (billable only, no-charge tag, 6-minute round-up per entry, project rates), invoicing from a Toggl export is filtering and arithmetic, and Toggl's own billable-amount report already does most of it.**

Author: Runhua Liu (XcutingUnicorn235, rl218)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, freelance invoicing

Difficulty: Medium
  - Reason: One short script over 43 to 154 CSV rows; the traps are rounding each entry up to 6 minutes (not the total), non-billable and `no-charge` entries, the period cut by start date (overnight entries in 005), every user's time, a project rate overriding the client rate, and combining two exports

Skill summary: From a Toggl Track "Detailed" time export and the hourly rates the person gives, it works out each client's billed hours and amount for a period, and the total

Background (non-technical general description): Freelancers and small studios log their working time in a time tracker such as Toggl and send each client a bill at the end of the month. Billing follows common conventions: time is charged in tenths of an hour, rounded up per entry; internal or non-billable time and favors marked as free are left out; some projects have a special rate; and the bill covers exactly the chosen period, even when the export covers more. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: Please work out what I should invoice for November. Brightwater Clinic is normally $150 an hour, but we agreed $95 for the Staff training project. Kestrel Foods is $135. Toggl export is attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any freelancer or studio billing hourly from Toggl can use it, and it can work with other invoicing or accounting skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Toggl detailed export and any set of client and project rates
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It fixes the billing conventions (6-minute rounding per entry, billable flag, `no-charge` tag, start-date periods, project rates) that change the invoice and that an agent would otherwise guess
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/bill.py reads the case's own CSV files from use-cases/files/, keeps the entries starting in the period that are billable and not tagged `no-charge`, rounds each up to tenths of an hour, applies the project or client rate the verifier copies from the prompt and rounds each client half up to the cent; every rule and the answer format are in the skill
- Too vague, what it would miss: Not too vague; every client line and the total must match exactly, in A to Z order, and extra or missing lines fail
- Corner cases: Rates are whole dollars, so amounts never have more than one decimal and "halves up" is never exercised. A billable entry with an empty client would crash the solver (no rate), but every empty-client row in 001, 002 and 006 is non-billable. Otherwise none found

Feedback from human on verifiers:


## Updates from student PRs

### PR #60 (XcutingUnicorn235, rl218): rl218 tasks: fix schema-mapper and meeting-scheduler, add listening-recap, timesheet-invoice, run-splits
- Merged: yes
- What changed: new task. SKILL.md (per-client invoice totals from Toggl Track detailed-report CSVs: each entry rounded up to 6 minutes, entries tagged no-charge left out, every user's time, a project rate overrides the client rate, an entry dated by its start, each client's total rounded half up to the cent; one or several files); env/ with no dependencies; 10 cases with Toggl_time_entries_*.csv files (one month, a team export, project rates, a three-week period across two monthly files, a week); solver verifiers/bill.py and verifier_001-010.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, all with real-format Toggl detailed exports and natural one- or two-sentence prompts. Each tests something different: 001 a plain month with non-billable admin; 002 an export from mid-October, November only; 003 billable entries tagged `no-charge`; 004 a project rate; 005 overnight entries crossing both month ends; 006 a three-person team plus a project rate; 007 152 short support tickets (median under 8 minutes), where per-entry rounding dominates; 008 a client (Kaya Imports) with only non-billable time, which gets no line; 009 a three-week period across two monthly exports; 010 one week, two users, a project rate and `no-charge`. 006 and 010 reuse 004's project-rate rule but add a team. No template, no weak case.
- New problems: none. `./run.sh check task=timesheet-invoice` reports only the expected 001-005 count line; all ten verifiers load and compute their answers. Minor: 005's prompt hints at the overnight trap ("I worked some very late nights around the end of the month"), and no case exercises the half-up cent rule (whole-dollar rates).
- **Suggested decision: done** — move from new to done: natural prompts, realistic exports, a code-computed verifier from each case's own files, and ten cases that each test a distinct rule of the skill.
