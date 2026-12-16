# [ ] yw251-cron-window-audit

**Decision (suggested by AI): revise-needed. A real ops chore (which scheduled job runs fall in a maintenance freeze) with a code-computed verifier, but the prompts name the trap each case tests (002 even states the touching-endpoint rule), the job IDs label the answer (exact-before, spill-into, late-safe), and the inputs are 2-8 jobs that can be checked by hand**

Author: yw251, with RixinLiu (rl165), PR #78
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: scheduling, cron expansion and interval overlap

Difficulty: Easy
  - Reason: Each case has 2-8 jobs and 3-36 evaluated runs over a few days, so the conflicts can be listed by hand or with a short script (or croniter); the only non-standard rules (skip disabled and exempt jobs, half-open intervals, ignore zero-length windows, runs spilling past the audit end) are hinted in most prompts

Skill summary: It expands each enabled, non-exempt job's 5-field UTC cron schedule over an audit window, counts the runs, and lists every run whose duration overlaps a maintenance blackout, with the blackout IDs it hits

Background (non-technical general description): Servers run scheduled jobs (backups, reports, data syncs) on fixed timetables written as cron schedules. Before planned maintenance, when databases or networks are down, an operations team checks which job runs would fall into or run into those blackout windows so they can move or pause them. The rules are summarized in the skill.

## [ ] Task prompt

- Example: We have two database maintenance freezes planned during the first week of April 2026, from midnight UTC on April 1 through midnight UTC on April 8. Can you check our attached cron jobs against the blackout calendar and report which runs conflict?
- Natural or too structured: Too structured in most cases
  - Reason: 001, 003, 005 and 006 read like real requests, but the others announce the edge they test: 002 "Jobs that finish right as the freeze starts should be fine" restates the skill's endpoint rule; 004 "some cron entries write Sunday as 7 while others use 0 plus stepped minute ranges"; 007 "two jobs that kick off at the exact same minute"; 008 "One job runs only on February 29 and another runs on the 31st"; 009 "strictly inside ... spills over"; 010 "includes a cancelled zero-length window". Every prompt also spells each bound as "midnight UTC on ..."

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: The jobs.json fields (`enabled`, `allow_in_blackout`, `duration_minutes`) and the blackouts.csv columns are one team's export format, and the skip and overlap rules are that team's policy
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any audit window, job list and blackout calendar in that format
- Reasonable: Yes
  - Reason: Checking cron jobs against maintenance windows is a real pre-maintenance step; the skill states Vixie cron (0 and 7 both Sunday, dom/dow OR when both restricted) and half-open overlap precisely
- Why this specific skill: Without it the agent would not know to skip exempt jobs, that touching an endpoint is no conflict, to drop zero-length windows, or the exact answer lines
- Could other common skills do it: Mostly
  - Reason: Cron expansion and interval overlap are standard (croniter does the expansion); only the skip rules and the output form come from the skill

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/cron_audit.py reads the case's own jobs.json and blackouts.csv from use-cases/files/ (cron_audit.py:84-95), expands each schedule with its own Vixie parser (parse_field, expand_cron, cron_audit.py:18-80) and computes the count and conflict lines; each verifier only gives the audit window from its prompt. Every rule it applies is in SKILL.md
- Too vague, what it would miss: Not too vague; the count and every conflict line are compared exactly, in order (cron_audit.py:132-137)
- Corner cases: Lines are stripped and blank lines dropped (cron_audit.py:125), but spacing inside a line must be one space, and the timestamps must end in `Z`. The parser maps dow 7 to 0 and treats `*/s` in dom or dow as restricted, as the skill states ("unrestricted only when the entire field is literally `*`"), which differs from real Vixie cron, where a field starting with `*` counts as unrestricted; no case uses `*/s` in dom or dow, so it does not matter here. No case uses `a/s` in dow, where `1/2` would include 7, i.e. Sunday

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #78 (RixinLiu, yw251): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: new task: skill audit-cron-windows (expand 5-field UTC cron schedules over an audit window and report the non-exempt runs that overlap maintenance blackouts), env/, solver verifiers/cron_audit.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py; the PR says it replaces yw251's dropped tasks
- Review points it touches: All fields are new. Verifier: the 10-case check passes on the merged branch
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, answers computed by the solver (Evaluated runs / conflicts): 001 36/3, 002 4/2, 003 8/3, 004 9/5, 005 6/1, 006 8/none, 007 3/3, 008 4/2, 009 6/1, 010 23/5. Each turns on one rule: 002 touching endpoints, 003 dom/dow OR, 004 Sunday as 0 and 7 with stepped ranges, 005 disabled and exempt jobs skipped, 006 all conflicts avoided, 007 same-minute tie order and a run hitting three windows, 008 Feb 29 and the 31st, 009 a run spilling past the audit end, 010 everything together plus a zero-length window. Weak: 006 repeats 002's touching endpoint (backup-early 01:00-02:00 against a 02:00 freeze) and 005's skips, with a "none" answer; 009's late-safe again tests only the touching endpoint. The data is invented test fixtures, not a team's real jobs: job IDs name the case (`exact-before`, `spill-into`, `exact-after`, `sun-zero`, `sun-seven`, `dom-dow-or`, `edge-touch`, `late-spiller`, `late-safe`), and window reasons are snake_case labels.
- New problems: the prompts and job IDs give away the trap each case tests (see Task prompt), so the cases mostly test whether the agent reads the hint rather than the skill; with 2-8 jobs per case the task is easy. `./run.sh check task=yw251-cron-window-audit` stops only on the expected 001-005 line (the case set has 10); every verifier computes its EXPECTED (run here).
- **Suggested decision: revise-needed** — move from new to revise-needed: rewrite 002, 004 and 007-010 so they no longer name the edge case, give jobs realistic names (an export of a real scheduler's jobs), and make the job lists larger so the answer cannot be read off by hand.
