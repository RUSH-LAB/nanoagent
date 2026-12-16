# [ ] daily-distinct-counter

**Decision:**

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

### PR #98 (raghavbollam, rrb6): Raghav Reddy Bollam (rrb6) - task submissions
- Merged: yes (new task, replacing the student's dropped gitignore-decision-explainer). ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/count-daily-users/SKILL.md, use-cases/001-010.json with files/ (CSV exports with a timestamp,user_id header), verifiers/daily.py and verifier_001-010.py, each computing EXPECTED from the case's own CSVs. The skill counts distinct users per UTC day over the requested date range, combining several exports, reading CSV quoting, skipping rows without exactly two fields, blank IDs and timestamps that are invalid or have no time zone, converting to UTC before choosing the day; output one 'YYYY-MM-DD: count' line per day, zero days included. Cases: 002 local-time desks over New Year's; 003 IDs with leading zeros; 004 a recovered partial export with malformed rows; 005 separate web and mobile exports; 006 logins that include the branch ('Park, Jo (Central)' and 'Park, Jo (East)' count as two IDs); 007 the DST clock change; 008 a cutover export with traffic outside the range; 009 leap day 2024 with +05:30/+05:45 offsets; 010 three exports with buffered retries
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: a read of the files found 004's and 009's CSVs are built as edge-case fixtures (one malformed row after another; timestamps at .999/.001 around midnight in +05:30), and in 006 the skill's opaque-ID rule counts one reader at two branches twice while the prompt asks for 'different readers'; the job is counting distinct pairs in a CSV, which write-task's section 1a lists as a general coding exercise
- Your update:
