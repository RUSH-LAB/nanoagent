# [ ] log-failure-detection

**Decision: Drop. Too specific to an invented scenario (a made-up scheduler log format) and developer work: working out each overnight job's last status is something the scheduler itself already shows and alerts on, and sorting events and taking the last one is a general coding exercise any model can do without the skill**

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, job scheduling

Skill summary: It works out the final status of each named scheduled job from a merged log of events from several workers and lists the jobs that need attention

Background (non-technical general description): Companies run scheduled background jobs, such as nightly data loads or backups, and a job scheduler writes a log of when each job was queued, started, failed or succeeded. Operations staff read these logs, often merged from several machines, to find which jobs need attention

## [ ] Task prompt

- Example: Morning. Can you tell me which of last night's jobs need attention? We expect etl-orders, etl-customers, rebuild-search-index, export-finance, nightly-backup and purge-temp-files. The scheduler's log is attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on this scheduler's log format (timestamp, seq, job id and QUEUED, START, ERROR or SUCCESS) and on which final statuses need attention
    - Why bundle: Anyone who runs scheduled jobs can use it, and it can work together with other operations skills
- Unique and specific to the task prompt: No
  - Reason: It works for any scheduler log and any list of jobs
- Reasonable: No
  - Reason: It is developer work on an invented log format, which the scheduler itself already covers
- Why this specific skill: The status comes from the latest event by timestamp and then seq, not from file order, and a job that started and never finished needs attention
- Could other common skills do it: No
  - Reason: The log format and the rules that order by seq and treat running as needing attention exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each named job's status and the attention line, which is what the prompts ask. The expected lines come from replay() in jobs.py on the jobs typed from the prompt and the case's scheduler.log, ignoring unnamed jobs and worker notes. The format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every job's status and the final attention list are compared exactly, in order
- Corner cases: None found; the logs list events out of time order and carry notes such as heartbeats, and jobs.py sorts by timestamp then seq. It sorts the timestamp as text, which works only for the fixed 20-character Z form every log uses

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #85 (JamesVescovo24, jv88): jv88: extend and validate five tasks with cases 006–010

- Merged: yes (the merge keeps staff's removal of dependency-ordering)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (a crontab instead of named jobs, overlapping exports, one log per machine, a machine with a wrong clock, the status at a given moment); SKILL.md and the solver verifiers/jobs.py change so repeated `seq` numbers are allowed and only break timestamp ties
- Review points it touches: Decision (drop: invented scheduler log format; sort events and take the last): not addressed. Verifier: the 10-case check passes on the merged branch
- Your update:
